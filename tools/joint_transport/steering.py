"""Bound DDG4 factories and unsmeared tracker and calorimeter hits."""
import os
import ROOT
from DDSim.DD4hepSimulation import DD4hepSimulation

for lib in os.environ["JOINT_LIBS"].split(os.pathsep):
    if ROOT.gSystem.Load(lib) < 0:
        raise RuntimeError(lib)


def configure(kernel):
    import ROOT
    if not ROOT.gInterpreter.Declare("void initializeJointMaps();"):
        raise RuntimeError("Map hook unavailable")
    ROOT._joint_init = lambda: ROOT.initializeJointMaps()
    kernel.get().register_initialize(ROOT._joint_init)


SIM = DD4hepSimulation()
SIM.physics.setupUserPhysics(configure)
SIM.action.run = "JointRun/Audit"
SIM.action.event = "JointEvents/Observer"
SIM.action.step = "JointSteps/Deposit"
SIM.action.calo = "Geant4CalorimeterAction"
SIM.action.tracker = "Geant4TrackerAction"
SIM.filter.calo = "edep0"
SIM.filter.tracker = "edep0"
SIM.random.enableEventSeed = True
