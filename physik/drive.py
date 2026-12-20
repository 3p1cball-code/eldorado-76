"""THM-425, open front differential, non-locking converter. Test tune."""
j['powertrain']=[['type','name','inputName','inputIndex'],
    ['combustionEngine','mainEngine','dummy',0],['torqueConverter','torqueConverter','mainEngine',1],
    ['automaticGearbox','gearbox','torqueConverter',1],
    ['differential','diffF','gearbox',1,dict(diffType='open',gearRatio=hp['final_ratio'],friction=6)],
    ['shaft','leftDrive','diffF',1,dict(connectedWheel='FL',breakTriggerBeam='axleFL',friction=2)],
    ['shaft','rightDrive','diffF',2,dict(connectedWheel='FR',breakTriggerBeam='axleFR',friction=2)]]
# Round 10: the curve peaked at 530 Nm and gave 215 hp at 3600/min. Scaled to
# the factory net rating of the carburettor L67: 488 Nm at 2000/min, 190 hp
# (142 kW, 376 Nm) at 3600/min. Shape unchanged, interpolated between both.
_curve=[[0,0],[450,247],[800,395],[1200,480],[1600,515],[2000,530],
        [2400,521],[2800,499],[3200,470],[3600,426],[4000,356],[4500,252],[5000,126]]
def _net(rpm):
    a,b=488/530,376/426
    return a if rpm<=2000 else b if rpm>=3600 else a+(b-a)*(rpm-2000)/1600
TORQUE=float(next((a[9:] for a in sys.argv if a.startswith('--torque=')),1))
j['mainEngine']={'torque':[['rpm','torque']]+[[r,round(t*_net(r)*TORQUE,1)] for r,t in _curve],
                 'idleRPM':625,'maxRPM':4650,'inertia':.36,'friction':29,'dynamicFriction':.05,
                 'engineBrakeTorque':46,'burnEfficiency':.26,'energyStorage':'mainTank','requiredEnergyType':'gasoline',
                 'torqueReactionNodes:':['e0L0','e0R0','e1L1'],'engineBlock:':['e0L1','e1R1'],
                 'soundConfig':'eld76Intake','soundConfigExhaust':'eld76Exhaust','thermalsEnabled':False,
                 'starterSample':'event:>Engine>Starter>v8_19xy_eng','starterSampleExhaust':'event:>Engine>Starter>v8_19xy_exh',
                 'shutOffSampleEngine':'event:>Engine>Shutoff>v8_19xy_eng','shutOffSampleExhaust':'event:>Engine>Shutoff>v8_19xy_exh',
                 'starterVolume':.76,'starterVolumeExhaust':.76,'shutOffVolumeEngine':.76,'shutOffVolumeExhaust':.76,
                 'starterThrottleKillTime':1,'idleRPMStartRate':1.25,'idleRPMStartCoef':1}
# Samples of the stock 1970s big-block V8 (Moonhawk), EQ after its jbeam. High shelf lowered:
# full exhaust, mufflers and a closed cabin of a luxury car.
j['eld76Intake']=dict(sampleName='V8_cross_engine',intakeMuffling=1,mainGain=-2,onLoadGain=1,offLoadGain=.66,
                      maxLoadMix=.7,minLoadMix=0,lowShelfGain=6,lowShelfFreq=120,highShelfGain=0,highShelfFreq=3500,
                      eqLowGain=8,eqLowFreq=750,eqLowWidth=.5,eqHighGain=0,eqHighFreq=2500,eqHighWidth=.2,
                      fundamentalFrequencyCylinderCount=8,eqFundamentalGain=-3)
j['eld76Exhaust']=dict(sampleName='V8_cross_exhaust',mainGain=-3,onLoadGain=1,offLoadGain=.7,maxLoadMix=.8,minLoadMix=0,
                       lowShelfGain=-9,lowShelfFreq=90,highShelfGain=-4,highShelfFreq=2000,eqLowGain=6,eqLowFreq=300,
                       eqLowWidth=.5,eqHighGain=0,eqHighFreq=2500,eqHighWidth=.2,fundamentalFrequencyCylinderCount=8,
                       eqFundamentalGain=-3)
j['gearbox']={'gearRatios':[-2.08,0,*hp['forward']],'friction':9,'dynamicFriction':.014,
              'gearChangeTime':.53,'gearboxNode:':['e2L0']}
j['torqueConverter']={'converterDiameter':.327,'converterStiffness':10,'couplingAVRatio':.9,'stallTorqueRatio':2.04}
j['vehicleController']={'automaticModes':'PRND21','lowShiftDownRPM':850,'lowShiftUpRPM':1640,
                        'highShiftDownRPM':2100,'highShiftUpRPM':3800,'calculateOptimalLoadShiftPoints':False}
j['energyStorage']=[['type','name'],['fuelTank','mainTank']]
j['mainTank']={'fuelCapacity':104,'startingFuelCapacity':104,
               'fuel':{'[engineGroup]:':['eldTank']},'energyType':'gasoline'}
for row in j['nodes'][1:]:
    if row[0] in ['r12L0','r12R0','r13L0','r13R0']:row[-1]['engineGroup']='eldTank'
