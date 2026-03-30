"""Preprocessing MRS Data:

Reference
https://suspect.readthedocs.io/en/latest/notebooks/consensus_playground.html

@author: niall
"""
# Global import
import os
import suspect
import nipype
import pickle
import nibabel as ni
import numpy as np

# Local import
from os.path import join as opj
import matplotlib.pyplot as plt
from glob import glob
from nipype.interfaces import fsl

# configurate Paths
data_dir = "/media/paul/data/tyh_lab/projects/CS-MRI001"
odir = "/media/paul/data/tyh_lab/projects/CS-MRI001/derivatives/mrsprep"
subjects = ["sub-051", "sub-052", "sub-053", "sub-054", "sub-055",
            "sub-056", "sub-057", "sub-058", "sub-059", "sub-060"]

def load_data(sub, t1_file):
    # Load T1 image
    aff = ni.load(t1_file).affine
    t1 = suspect.image.load_nifti(t1_file)

    # Load data and dump weird first image
    mrs_file = opj(data_dir, sub, "mrs", f"{sub}_vox-acc_typ-gsh_svs.dat")
    water_file = opj(data_dir, sub, "mrs", f"{sub}_vox-acc_typ-ref_svs.dat")

    # Load water data
    data = suspect.io.load_twix(mrs_file)
    wref = suspect.io.load_twix(water_file)

    # Seimen scann signal location
    data = data[:, 1]
    wref = wref[:, 1]

    return t1, aff, data, wref

def preprocess_data(data, wref, sub, noise_points=256, no_coils=32):
    # Calculate noise between coil
    noise = data[:, :, -noise_points:]
    noise = np.moveaxis(noise, -2, 0).reshape((no_coils, -1))

    # Whiten data (WSVD) value
    # Rodgers, C. T., & Robson, M. D. (2010)
    white_data = suspect.processing.channel_combination.whiten(data, noise)
    white_wref = suspect.processing.channel_combination.whiten(wref, noise)

    # Combine channels with SVD (i.e weight water reference singal for greater SNR)
    channel_weights = suspect.processing.channel_combination.svd_weighting(np.mean(white_wref, axis=0))
    cc_data = suspect.processing.channel_combination.combine_channels(white_data, channel_weights)
    cc_wref = suspect.processing.channel_combination.combine_channels(white_wref, channel_weights)

    # Correct frequency drift
    sr_data = suspect.processing.frequency_correction.correct_frequency_and_phase(cc_data, cc_data[0], method="sr")
    sr_wref = suspect.processing.frequency_correction.correct_frequency_and_phase(cc_wref, cc_wref[0], method="sr")

    # Average data
    ave_data = np.mean(sr_data, axis=0)
    ave_wref = np.mean(sr_wref, axis=0)

    # Eddy current correction
    eddy_current = np.unwrap(np.angle(ave_wref))
    ec_smooth = suspect.processing.denoising.sliding_gaussian(eddy_current, 32)
    ecc = np.exp(-1j * ec_smooth)
    ec_data = ave_data * ecc
    ec_wref = ave_wref * ecc

    # Remove residual water signal
    components = suspect.processing.water_suppression.hsvd(ec_data, 30)
    water_components = [component for component in components if component["frequency"] < 60]
    water_fid = ec_data.inherit(suspect.processing.water_suppression.construct_fid(water_components, ec_data.time_axis()))
    dry_data = ec_data - water_fid

    # Plot all preprocessing parameters
    fig = plt.figure(figsize=(8.25, 11.75))
    gs = fig.add_gridspec(ncols=2, nrows=3, wspace=.5)

    # Noise covariance between coils
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.imshow(np.cov(noise).real)

    # Noise covariance after prewhitening
    w_noise = white_data[:, :, -noise_points:]
    w_noise = np.moveaxis(w_noise, -2, 0).reshape((no_coils, -1))
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.imshow(np.cov(w_noise).real)

    # Calculate frequency drift
    spectra = cc_data.spectrum()
    frequency_slice = spectra.slice_ppm(3.5, 1.9)
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.imshow(spectra[:, frequency_slice].T.real, extent=[0, 160, 1.9, 3.5], aspect="auto")

    # Drift corrected data
    sr_spectra = sr_data.spectrum()
    frequency_slice = sr_spectra.slice_ppm(3.5, 1.9)
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.imshow(sr_spectra[:, frequency_slice].T.real, extent=[0, 160, 1.9, 3.5], aspect="auto")

    # ECC
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.plot(np.unwrap(np.angle(ave_wref)))
    ax5.plot(np.unwrap(np.angle(ec_wref)))

    # Water signal & data with water removed
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.plot(ave_data.frequency_axis_ppm(), ave_data.spectrum().real)
    ax6.plot(dry_data.frequency_axis_ppm(), dry_data.spectrum().real)
    ax6.set_xlim([5, 0])

    if os.path.exists(opj(odir, sub)) != True:
        os.makedirs(opj(odir, sub))

    # Save plot
    fig.savefig(opj(odir, sub, "preprocessing.png"), dpi=300, bbox_inches="tight")
    #plt.show()
    return dry_data, ec_wref

# Get tissue composition
def classify_tissues(t1_file):
    """
    Given a NIFTI file containing a T1 head image, run the FSL tools BET and FAST
    to extract the brain and classify it into white matter, grey matter and CSF
    labels, then return 3 image volumes with the voxelwise probabilities of
    membership of each label.
    """
    workflow = nipype.Workflow(name="classify_tissues")
    bet = nipype.Node(fsl.BET(frac=0.5,
                              robust=True),
                      name="bet")
    fast = nipype.Node(fsl.FAST(output_type="NIFTI",
                                number_classes=3),
                       name="fast")
    workflow.connect([(bet, fast, [("out_file", "in_files")])])
    bet.inputs.in_file = os.path.abspath(t1_file)
    result = workflow.run()
    for node in result.nodes():
        if node.name == "fast":
            wm = suspect.image.load_nifti(node.result.outputs.partial_volume_files[2])
            gm = suspect.image.load_nifti(node.result.outputs.partial_volume_files[1])
            csf = suspect.image.load_nifti(node.result.outputs.partial_volume_files[0])
    return wm, gm, csf

def tissue_correct(t1, data, wm, gm, csf, sub, aff):
    voxel_mask = suspect.image.create_mask(data, t1)
    voxel_volume = np.sum(voxel_mask)
    f_wm = np.sum(wm * voxel_mask) / voxel_volume
    f_gm = np.sum(gm * voxel_mask) / voxel_volume
    f_csf = np.sum(csf * voxel_mask) / voxel_volume

    # Calculate molar concentration factor
    aq_factor = suspect.fitting.molar_concentration_factor(f_wm, f_gm, f_csf, data.te, data.tr)

    # Save mask and T1
    out = voxel_mask.astype("int32")
    out = ni.Nifti1Image(out, aff)
    if os.path.exists(opj(odir, sub)) != True:
            os.makedirs(opj(odir, sub))
    out.to_filename(opj(odir, sub, "voxel_mask.nii.gz")) # Problem here that the orientation of the voxel

    # mask has been changed from the anatomical image. Why????
    out = ni.Nifti1Image(t1, aff)
    out.to_filename(opj(odir, sub, "T1.nii.gz"))
    return aq_factor

def plot_result(fit, t1, data, sub):
    # Calculate voxel location
    voxel_centre_index = t1.from_scanner(*data.position).round().astype(int)
    corner_coords_voxel = [[0, -0.5, -0.5],
                           [0, 0.5, -0.5],
                           [0, 0.5, 0.5],
                           [0, -0.5, 0.5],
                           [0, -0.5, -0.5]]
    corner_coords = np.array([t1.from_scanner(*data.to_scanner(*coord)) for coord in corner_coords_voxel])

    # Make plot
    fig = plt.figure(figsize=(8.25, 5))
    gs = fig.add_gridspec(ncols=2, nrows=1, wspace=.5)
    ax1 = fig.add_subplot(gs[0, 0])
    #ax1.imshow(t1[:, :, voxel_centre_index[1]], cmap=plt.cm.gray)
    #ax1.plot(corner_coords[:, 0], corner_coords[:, 1], "yellow")
    #ax1.set_xlim([0, t1.shape[2] - 1])
    #ax1.set_ylim([t1.shape[1] - 1, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(fit["plots"]["data"].frequency_axis_ppm(), fit["plots"]["data"].real)
    ax2.plot(fit["plots"]["data"].frequency_axis_ppm(), fit["plots"]["fit"].real + fit["plots"]["baseline"].real)
    ax2.plot(fit["plots"]["data"].frequency_axis_ppm(), fit["plots"]["metabolites"]["NAA"].real - 25)
    ax2.plot(fit["plots"]["data"].frequency_axis_ppm(), fit["plots"]["metabolites"]["Cr"].real + fit["plots"]["metabolites"]["PCr"].real - 50)
    ax2.plot(fit["plots"]["data"].frequency_axis_ppm(), fit["plots"]["metabolites"]["Glu"].real - 75)
    ax2.set_xlim([5, 0.0])

    if os.path.exists(opj(odir, sub)) != True:
        os.makedirs(opj(odir, sub))

    #plt.ioff()
    fig.savefig(opj(odir, sub, "tarquin-result.png"), dpi=300, bbox_inches="tight")
    #plt.show()


def analyse_press(sub):
    t1_file = opj(data_dir, sub, "anat", f"{sub}_T1w.nii.gz")
    print("Loading data")

    t1, aff, data, wref = load_data(sub, t1_file)
    print("Preprocessing data")

    dry_data, ec_wref = preprocess_data(data, wref, sub, noise_points=256, no_coils=44)
    print("Calculating tissue correction factor")

    wm, gm, csf = classify_tissues(t1_file)
    aq_factor = tissue_correct(t1, data, wm, gm, csf, sub, aff)

    # Fit with tarquin
    print("Fitting data")
    fit = suspect.fitting.tarquin.process(dry_data, ec_wref, aq_factor=aq_factor)
    if os.path.exists(opj(odir, sub)) != True:
        os.makedirs(opj(odir, sub))

    # Save files
    with open(opj(odir, sub, "tarquin-fitting-output.pkl"), "wb") as fname:
        pickle.dump(fit, fname)

    plot_result(fit, t1, data, sub)

if __name__ == "__main__":
    for subject in subjects:
        analyse_press(subject)
