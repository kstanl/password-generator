"""
Traffic Light Control System

Simulates a configurable traffic light controller supporting:
- Single and multi-intersection management
- Pedestrian crossing requests
- Emergency vehicle preemption
- Configurable phase timings
"""

import time
import threading
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Optional


class LightState(Enum):
    RED = "RED"
    YELLOW = "YELLOW"
    GREEN = "GREEN"


class Direction(Enum):
    NORTH_SOUTH = "North-South"
    EAST_WEST = "East-West"


@dataclass
class PhaseConfig:
    green_duration: float = 30.0   # seconds
    yellow_duration: float = 5.0   # seconds
    red_duration: float = 30.0     # seconds
    pedestrian_extra: float = 10.0 # extra time added on pedestrian request


class TrafficLight:
    """Represents a single traffic light head."""

    STATE_COLORS = {
        LightState.RED: "\033[91mRED   \033[0m",
        LightState.YELLOW: "\033[93mYELLOW\033[0m",
        LightState.GREEN: "\033[92mGREEN \033[0m",
    }

    def __init__(self, name: str):
        self.name = name
        self._state = LightState.RED
        self._lock = threading.Lock()

    @property
    def state(self) -> LightState:
        with self._lock:
            return self._state

    @state.setter
    def state(self, new_state: LightState):
        with self._lock:
            self._state = new_state

    def is_go(self) -> bool:
        return self.state == LightState.GREEN

    def __repr__(self) -> str:
        return f"TrafficLight({self.name}: {self.state.value})"

    def display(self) -> str:
        color = self.STATE_COLORS[self.state]
        return f"  [{self.name}] {color}"


@dataclass
class IntersectionPhase:
    """One phase of an intersection cycle."""
    active_direction: Direction
    config: PhaseConfig = field(default_factory=PhaseConfig)


class Intersection:
    """
    Manages a 4-way intersection with two crossing directions.

    Cycle:
        1. North-South GREEN  (+ pedestrian extension if requested)
        2. North-South YELLOW
        3. East-West   GREEN  (+ pedestrian extension if requested)
        4. East-West   YELLOW
        (all-red clearance between phases)
    """

    ALL_RED_CLEARANCE = 2.0  # seconds of all-red between phases

    def __init__(self, name: str, config: Optional[PhaseConfig] = None):
        self.name = name
        self.config = config or PhaseConfig()

        self.lights = {
            Direction.NORTH_SOUTH: TrafficLight(f"{name} N-S"),
            Direction.EAST_WEST:   TrafficLight(f"{name} E-W"),
        }

        self._active_direction: Direction = Direction.NORTH_SOUTH
        self._current_state: LightState = LightState.RED
        self._pedestrian_request: dict[Direction, bool] = {
            Direction.NORTH_SOUTH: False,
            Direction.EAST_WEST:   False,
        }
        self._emergency_preempt = False
        self._running = False
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def request_pedestrian_crossing(self, direction: Direction):
        """Request a pedestrian walk signal for the given direction."""
        with self._lock:
            self._pedestrian_request[direction] = True
        print(f"  [Pedestrian] Walk request for {direction.value} at {self.name}")

    def trigger_emergency(self):
        """Preempt normal cycle — all lights go RED immediately."""
        with self._lock:
            self._emergency_preempt = True
        print(f"  [Emergency] Preemption triggered at {self.name}!")

    def clear_emergency(self):
        """Resume normal cycle after emergency."""
        with self._lock:
            self._emergency_preempt = False
        print(f"  [Emergency] Cleared at {self.name}, resuming normal cycle.")

    def start(self):
        """Start the controller loop in a background thread."""
        self._running = True
        self._thread = threading.Thread(target=self._run_cycle, daemon=True, name=f"intersection-{self.name}")
        self._thread.start()

    def stop(self):
        """Stop the controller loop."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)

    def status(self) -> str:
        lines = [f"\n=== Intersection: {self.name} ==="]
        for direction, light in self.lights.items():
            lines.append(light.display())
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Internal cycle logic
    # ------------------------------------------------------------------

    def _set_all_red(self):
        for light in self.lights.values():
            light.state = LightState.RED

    def _apply_phase(self, active_dir: Direction, state: LightState):
        """Set active direction light; opposite is always RED."""
        self.lights[active_dir].state = state
        opposite = self._opposite(active_dir)
        self.lights[opposite].state = LightState.RED

    @staticmethod
    def _opposite(direction: Direction) -> Direction:
        return Direction.EAST_WEST if direction == Direction.NORTH_SOUTH else Direction.NORTH_SOUTH

    def _check_emergency(self) -> bool:
        with self._lock:
            return self._emergency_preempt

    def _consume_pedestrian(self, direction: Direction) -> bool:
        with self._lock:
            requested = self._pedestrian_request[direction]
            self._pedestrian_request[direction] = False
            return requested

    def _sleep_interruptible(self, duration: float, interval: float = 0.5) -> bool:
        """Sleep for duration, returning False early if emergency triggers."""
        elapsed = 0.0
        while elapsed < duration:
            if not self._running:
                return False
            if self._check_emergency():
                return False
            time.sleep(min(interval, duration - elapsed))
            elapsed += interval
        return True

    def _wait_emergency_clear(self):
        self._set_all_red()
        while self._check_emergency() and self._running:
            time.sleep(0.5)

    def _run_cycle(self):
        """Main cycle: alternate between N-S and E-W phases."""
        directions = [Direction.NORTH_SOUTH, Direction.EAST_WEST]
        idx = 0

        while self._running:
            if self._check_emergency():
                self._wait_emergency_clear()
                continue

            active = directions[idx % 2]
            idx += 1

            # --- GREEN phase ---
            green_time = self.config.green_duration
            if self._consume_pedestrian(active):
                green_time += self.config.pedestrian_extra
                print(f"  [Pedestrian] Extended GREEN for {active.value} at {self.name} (+{self.config.pedestrian_extra}s)")

            self._apply_phase(active, LightState.GREEN)
            print(self.status())
            if not self._sleep_interruptible(green_time):
                self._wait_emergency_clear()
                continue

            # --- YELLOW phase ---
            self._apply_phase(active, LightState.YELLOW)
            print(self.status())
            if not self._sleep_interruptible(self.config.yellow_duration):
                self._wait_emergency_clear()
                continue

            # --- All-RED clearance ---
            self._set_all_red()
            print(self.status())
            if not self._sleep_interruptible(self.ALL_RED_CLEARANCE):
                self._wait_emergency_clear()
                continue


class TrafficLightController:
    """Top-level controller managing one or more intersections."""

    def __init__(self):
        self._intersections: dict[str, Intersection] = {}

    def add_intersection(self, name: str, config: Optional[PhaseConfig] = None) -> Intersection:
        intersection = Intersection(name, config)
        self._intersections[name] = intersection
        return intersection

    def get(self, name: str) -> Optional[Intersection]:
        return self._intersections.get(name)

    def start_all(self):
        for intersection in self._intersections.values():
            intersection.start()

    def stop_all(self):
        for intersection in self._intersections.values():
            intersection.stop()

    def status_all(self) -> str:
        return "\n".join(i.status() for i in self._intersections.values())


# ---------------------------------------------------------------------------
# Demo / simulation
# ---------------------------------------------------------------------------

def run_demo():
    print("=" * 50)
    print("  Traffic Light Control System — Demo")
    print("=" * 50)

    # Fast timings for demo purposes
    demo_config = PhaseConfig(
        green_duration=5.0,
        yellow_duration=2.0,
        red_duration=5.0,
        pedestrian_extra=3.0,
    )

    controller = TrafficLightController()
    main_st   = controller.add_intersection("Main St & 1st Ave", demo_config)
    park_ave  = controller.add_intersection("Park Ave & 2nd St",  demo_config)

    controller.start_all()

    try:
        # Let a couple cycles run, then simulate events
        time.sleep(6)

        print("\n>>> Pedestrian requests crossing on N-S at Main St & 1st Ave")
        main_st.request_pedestrian_crossing(Direction.NORTH_SOUTH)

        time.sleep(8)

        print("\n>>> Emergency vehicle approaching Park Ave & 2nd St!")
        park_ave.trigger_emergency()
        time.sleep(4)
        park_ave.clear_emergency()

        # Run a few more seconds then exit
        time.sleep(10)

    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        print("\nShutting down controller...")
        controller.stop_all()
        print("Done.")


if __name__ == "__main__":
    run_demo()
