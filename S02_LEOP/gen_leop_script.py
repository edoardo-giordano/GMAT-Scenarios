# Script generator for S02 - LEOP

import os
from pathlib import Path
from src.script_tools import *
from src.astrodynamics import jd_from_date
from S02_LEOP.leop_config import epoch, stations, nominal_state_GTO


def gen_script(state0, start_date, ground_stations, template_path, template_sim_path, sim_flag, output_script_path):
    '''This function generates a GMAT script ready to be run in the GUI'''


    #### ---- Epoch

    t0 = jd_from_date(start_date)
    mt0_GMAT_str = f"{t0 - 2430000.0:.10f}"                      # Modified JD (epoch 5  January  1941) --> for GMAT

    #### ----- Set the output path
    
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(repo_root, "S02_LEOP", "output")
    os.makedirs(output_dir, exist_ok=True)
    
    contact_output_path = os.path.join(output_dir, "ContactLocator.txt")
    eclipse_output_path = os.path.join(output_dir, "EclipseLocator.txt")

    # Set the file name

    filename = "GTO_" + str(int(float(mt0_GMAT_str))) + ".script"
    output_script_path = output_script_path + filename

    #### ----- Find and replace the placeholder in the gmat template 

    if sim_flag:
        template = Path(template_sim_path).read_text()
    else:
        template = Path(template_path).read_text()

    gs_block, observers_list = build_all_ground_stations(ground_stations, for_sim=sim_flag)
    observers_list_GT = observers_list.rstrip("}") + ", MySat}"                                 # for the Ground Track
    
    filled = (
        template
        .replace("{{EPOCH}}", mt0_GMAT_str)
        .replace("{{SMA}}", repr(float(state0["SMA"])))
        .replace("{{ECC}}", repr(float(state0["ECC"])))
        .replace("{{INC}}", repr(float(state0["INC"])))
        .replace("{{RAAN}}", repr(float(state0["RAAN"])))
        .replace("{{AOP}}", repr(float(state0["AOP"])))
        .replace("{{TA}}", repr(float(state0["TA"])))
        .replace("{{ECLIPSE_OUTPUT}}", repr(eclipse_output_path))
        .replace("{{CONTACT_OUTPUT}}", repr(contact_output_path))
        .replace("{{GROUND_STATIONS}}", gs_block)
        .replace("{{OBSERVERS_LIST}}", observers_list)
        .replace("{{OBSERVERS_LIST_GT}}", observers_list_GT)
    )
    
    Path(output_script_path).write_text(filled)

    if sim_flag:
        gmd_filepath = output_dir + "Sat_ground_range_and_doppler_measurements" + str(int(float(mt0_GMAT_str))) + ".gmd"
        gs_sim_data_block = build_add_to_GSsimData(ground_stations)
        final_time = str(float(mt0_GMAT_str) + 1)
        template = Path(output_script_path).read_text()
        filled = (
            template
            .replace("{{GMD_FILEPATH}}", repr(gmd_filepath))
            .replace("{{ADD_GS_TO_SIMDATA}}", gs_sim_data_block)
            .replace("{{FINAL_TIME}}", repr(final_time))
        )
        Path(output_script_path).write_text(filled)


    
if __name__ == "__main__":
    gen_script(
        state0 = nominal_state_GTO,
        start_date=epoch,
        ground_stations=stations,
        template_path=r"./S02_LEOP/gmat_files/leop_template.script",
        template_sim_path=r"./S02_LEOP/gmat_files/leop_sim_template.script",
        sim_flag=True,
        output_script_path="./S02_LEOP/gmat_files/generated/"
    )