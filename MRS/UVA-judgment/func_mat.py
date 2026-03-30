# Module import
import os
import time
import numpy as np
from nipype.interfaces import freesurfer as fs

# Function import
from os.path import join as opj
from glob import glob
from fsl.data import vest
from subprocess import call

# Custom import
from config import palm_path

def mat2txt(mat, ofdir):
    """Write matrix out for fsl glm type analysis
    args:
        mat     : Numpy array
        ofdir   : output file directory.
    """
    # Convert numpy array to vest formate
    content = vest.generateVest(mat)

    # Make sure output exist
    ddir = os.path.dirname(ofdir)
    os.makedirs(ddir, exist_ok=True)

    # Write out files
    with open(ofdir, "wt") as f: f.writelines(content)
    print(f"output: {ofdir}. Done!!!")

def mat2palmtxt(opath, configs):
    """Produce a PALM excution file.
        Takes in a list of lists and write out a PALM text files.
    args:
        opath    : Output path
        configs  : palm configuration in formate of a list of list,
                    each list container includes terminal options. (i.e.
                    ["-i", "##file##"], ["-T"])

    """
    with open(opath, "wt") as f:
        # Header
        f.write("# Configuration files for Palm.\n")
        f.write(f"# {time.ctime()}")
        f.write("\n")
        # write out each line of configuration files.
        for line in configs:
            if len(line) == 1:
                f.write(line[0]+"\n")
            else:
                f.write(" ".join(line)+"\n")

def palm(txt_path):
    call([palm_path, txt_path])
