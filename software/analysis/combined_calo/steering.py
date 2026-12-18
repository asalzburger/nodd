"""Combined raw-deposit response PROTOTYPE with serial maps and worker audit."""
from DDSim.DD4hepSimulation import DD4hepSimulation
import os
import ROOT

# macOS plugin discovery does not reliably scan task-local .components files.
# Load the exact hash-bound geometry and observer libraries before compact parsing.
for library in os.environ["NODD_COMBINED_LIBS"].split(os.pathsep):
    if ROOT.gSystem.Load(library) < 0:
        raise RuntimeError("Cannot load " + library)


def configure(kernel):
    import os
    import ROOT
    library = os.environ["NODD_COMBINED_AUDIT_LIBRARY"]
    if ROOT.gSystem.Load(library) < 0:
        raise RuntimeError("Cannot load the bound Combined audit library")
    if not ROOT.gInterpreter.Declare("void initializeCombinedResponseMaps(const std::string&, unsigned long);"):
        raise RuntimeError("Cannot declare serial Combined map initializer")

    def initialize():
        ROOT.initializeCombinedResponseMaps(os.environ["NODD_COMBINED_AUDIT"], int(os.environ["NODD_COMBINED_FORWARD_IDS"]))

    ROOT._hcal_response_initialize = initialize
    kernel.get().register_initialize(initialize)


SIM = DD4hepSimulation()
SIM.physics.setupUserPhysics(configure)
SIM.action.run = "nODDCombinedResponseAudit/CombinedResponseAudit"
SIM.random.enableEventSeed = True

SIM.action.event = "nODDCombinedObserver/CombinedObserver"
# DDSim appends actions on assignment. Register exactly one step observer.
SIM.action.step = ("nODDCombinedMidpoint/Midpoint" if os.environ["NODD_MIDPOINT"] == "1"
                   else "nODDCombinedStepObserver/CombinedStepObserver")
SIM.action.calo = "Geant4CalorimeterAction"
SIM.filter.calo = "edep0"
