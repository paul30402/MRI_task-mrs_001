import numpy as np
import matplotlib.pyplot as plt
import pickle as p
from os.path import join as opj
from cus_func import ld2rec

cwd = "/media/paul/mdd_plus/tyh_lab/projects/CS-MRI001/derivatives/mrsprep"
results = p.load(open(opj(cwd, "scales", "mrs_results.p"), "rb"))
arr = ld2rec(results)

glu_arr = arr[arr["name"] == "Glu"]
glx_arr = arr[arr["name"] == "Glx"]
tnaa_arr = arr[arr["name"] == "TNAA"]
tcr_arr = arr[arr["name"] == "TCr"]
ins_arr = arr[arr["name"] == "Ins"]
tcho_arr = arr[arr["name"] == "TCho"]

plt.plot(glx_arr["subject_id"], glx_arr["concentration"].astype(float), "o")
plt.plot(glu_arr["subject_id"], glu_arr["concentration"].astype(float), "o")
plt.plot(tnaa_arr["subject_id"], tnaa_arr["concentration"].astype(float), "o")
plt.plot(tcr_arr["subject_id"], tcr_arr["concentration"].astype(float), "o")
plt.plot(ins_arr["subject_id"], ins_arr["concentration"].astype(float), "o")
plt.plot(tcho_arr["subject_id"], tcho_arr["concentration"].astype(float), "o")
