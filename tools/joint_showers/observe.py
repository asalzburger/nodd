"""Add two observers to the unchanged DDG4 pilot action sequence."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[sys.argv.index("--steeringFile")+1]).resolve().parents[1]/"joint_transport"))
from steering import SIM

# DDSim action setters append, so the original observer remains enabled.
SIM.action.event = "ShowerEvents/Flow"
SIM.action.step = "ShowerSteps/Flow"
