# Tools for script generating

def build_ground_station_block(name: str, params: dict, for_sim: bool) -> str:

    # Generates the "Create GroundStation" for a single GS
    GS_block = (
            f"Create GroundStation {name};\n"
            f"{name}.CentralBody = Earth;\n"
            f"{name}.StateType = Spherical;\n"
            f"{name}.HorizonReference = Ellipsoid;\n"
            f"{name}.Location1 = {params['lat']};\n"
            f"{name}.Location2 = {params['lon']};\n"
            f"{name}.Location3 = {params['alt']};\n"
            f"{name}.MinimumElevationAngle = {params['min_elevation']};\n"
        )
    if for_sim:
        GS_block = GS_block + (
            f"{name}.Id = {params['Id']};\n"
            f"{name}.AddHardware =" + '{' + 'GroundTransmitter, GroundAntenna, GroundReceiver' + '};\n'
            f"{name}.IonosphereModel = 'IRI2007';\n"
            f"{name}.TroposphereModel = 'HopfieldSaastamoinen';\n"
        )

    return GS_block 
        

def build_all_ground_stations(ground_stations: dict, for_sim: bool) -> tuple[str, str]:

    # Generates the sequence of GS and the list that is required for the ContactLocator

    blocks = [build_ground_station_block(name, p, for_sim) for name, p in ground_stations.items()]
    definitions = "\n".join(blocks)
    observers_list = "{" + ", ".join(ground_stations.keys()) + "}"
    return definitions, observers_list

def build_add_to_GSsimData(ground_stations: dict):
    
    # Generates the block to add GS to GS Sim Data
    block =[]
    for name, p in ground_stations.items():
        single_GS = (
            f"{name}.ErrorModels =" + "{" + "GroundRange, GroundDoppler" + "};\n"
            f"GroundSimData.AddTrackingConfig =" + "{{" + f"{name},MySat,{name}" + "}" + f",Range,RangeRate" + "};\n"
        )
        block.append(single_GS)
    
    GSsimData_block = "\n".join(block)

    return GSsimData_block