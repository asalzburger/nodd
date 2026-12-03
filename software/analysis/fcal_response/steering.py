"""DES039 raw quartz deposition; no optical/SiPM response or production wiring."""
import os
import ROOT
from DDSim.DD4hepSimulation import DD4hepSimulation

for variable in ("NODD_FCAL_GEOMETRY_LIBRARY", "NODD_FCAL_AUDIT_LIBRARY"):
    if ROOT.gSystem.Load(os.environ[variable]) < 0:
        raise RuntimeError("Cannot load bound FCAL library: " + variable)


def configure(kernel):
    # DDSim executes steering with split globals/locals; callbacks import locally.
    import os
    import ROOT
    if not ROOT.gInterpreter.Declare("void initializeFCALResponseMaps(const std::string&, unsigned long);"):
        raise RuntimeError("Cannot declare FCAL map initializer")

    def initialize():
        ROOT.initializeFCALResponseMaps(os.environ["NODD_FCAL_AUDIT"],
                                       int(os.environ["NODD_FCAL_EXPECTED_RAW_IDS"]))

    ROOT._fcal_response_initialize = initialize
    kernel.get().register_initialize(initialize)


SIM = DD4hepSimulation()
SIM.physics.setupUserPhysics(configure)
SIM.action.run = "nODDFCALResponseAudit/FCALResponseAudit"
SIM.action.event = "nODDFCALObserver/FCALObserver"
SIM.action.step = "nODDFCALStepObserver/FCALStepObserver"
SIM.random.enableEventSeed = True
SIM.action.calo = "Geant4CalorimeterAction"
SIM.filter.calo = "edep0"  # exact positive raw deposited energy, no finite threshold
