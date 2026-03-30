# Module import
import os
import numpy as np
import nibabel as nib

# Function import
from os.path import join as opj
import matplotlib.pyplot as plt
import cmasher as m_cmp
from cmocean import cm as cmaps
from nilearn.plotting import plot_surf_stat_map

# Custom import
import config
from colorbar import bm_cbar
from surf_plot import gene_masked_img, create_stats_mask, trans_surf

# Plots
corrected_surf = True
plt_cmap = True
unthr_surf = True

# Types of correction
sec_dir = config.judg_rand_dir
plot_dir = config.judg_plot_dir
cons = ["c1", "c2"]
con = "cope-3v4_con-judg"

# conditions setup
corrs = ["cfwep", "uncp"]
ps = [0.05, 0.01]
title1 = "T values, $P_{FWE-corrected} < 0.05$"
title2 = "T values, $P_{Uncorrected} < 0.01$"
# title3 = "T values, $P_{FDR-corrected} < 0.01$"
titles = [title1, title2]

# surf maps config
cm = 1 / 2.54  # centimeters in inches
ratio = 1.5
fs_surf = (4 * cm * ratio, 3 * cm * ratio)
cmap = cmaps.curl
cmap_r = cmaps.curl_r
mesh_plot = "inflated"

# colormaps
fig_w = 8 * cm
fig_l = fig_w
# cm_l = 0.8*cm*ratio
cm_l = 1.1 * cm * ratio
cm_w = 2 * cm * ratio

cb1_title = "Preference > Similarity"
cb2_title = "Similarity > Preference"
cb1_title_co = cmaps.cmap_d["curl"](0.8)
cb2_title_co = cmaps.cmap_d["curl"](0.3)

for corr, thr_value, title in zip(corrs, ps, titles):
    # Matplotlib config
    thresh = -np.log10(thr_value)
    print(thresh)
    pmaps = [opj(sec_dir, con, f"{con}_vox_tstat_{corr}_{c}.nii") for c in cons]
    tmaps = [opj(sec_dir, con, f"{con}_vox_tstat_{c}.nii") for c in cons]

    # output names
    map_dir = opj(plot_dir, con, corr)
    mask_bin_opath = opj(map_dir, f"{con}_masked-{corr}_pvalue-{thr_value}_bin.nii.gz")
    mask_tmap_opath = opj(map_dir, f"{con}_masked-{corr}_pvalue-{thr_value}.nii.gz")
    opaths = [mask_bin_opath, mask_tmap_opath]
    os.makedirs(map_dir, exist_ok=True)

    # Masked images for plotting
    create_stats_mask(thresh, pmaps, tmaps, opaths)
    stat_img, fs_meshes, fs_sulcal = trans_surf(mask_tmap_opath)

    # Get max and min value
    #mask_mat = nib.load(mask_tmap_opath).get_fdata()
    #vmin = -int(mask_mat.max())
    #vmax = int(mask_mat.max())

    # Custom min-max based on Judgment results
    vmin = -11
    vmax = 11

    if corrected_surf:
        print(f"{con} : {vmin} & {vmax}")
        for hemi in ["left", "right"]:
            for view in ["medial", "lateral"]:
                fig = plt.figure(figsize=(fs_surf))

                plot_surf_stat_map(
                    stat_map=stat_img,
                    view=view,
                    hemi=hemi,
                    vmax=vmax,
                    vmin=vmin,
                    # title = f"surface {hemi} mesh",
                    surf_mesh=fs_meshes[mesh_plot],
                    bg_map=fs_sulcal,
                    colorbar=False,
                    threshold=0.1,
                    symmetric_cbar=True,
                    cmap=cmap,
                    figure=fig,
                )

                # Output path for each surface map
                ofn = f"{con}_tmap_hemi-{hemi}_view-{view}_corr-{corr}_thr-{thr_value}.png"
                opath = opj(map_dir, ofn)

                fig.savefig(opath, transparent=True, dpi=300)
                plt.close()

    if plt_cmap:
        # color maps configuration
        xlab_title = "T values"
        cb_range = [vmin, vmax]
        fs = (fig_w, cm_l)
        bi_cb_range = [0, vmax]

        cbar_ofdir = opj(map_dir, f"t-cbar-{con}.png")
        cbar1_ofdir = opj(map_dir, f"t-cbar-{con}_1.png")
        cbar2_ofdir = opj(map_dir, f"t-cbar-{con}_2.png")

        figbar = bm_cbar(
            cb_range, fs, title, cbar_ofdir, cmap, asymmetric=True, bg_blk=False
        )
        figbar_c1 = bm_cbar(
            bi_cb_range,
            fs,
            "",
            cbar1_ofdir,
            cmap,
            cond_title=cb1_title,
            title_c=cb1_title_co,
            asymmetric=False,
            bg_blk=False,
            wo_tick=True,
        )
        figbar_c2 = bm_cbar(
            bi_cb_range,
            fs,
            xlab_title,
            cbar2_ofdir,
            cmap_r,
            cond_title=cb2_title,
            title_c=cb2_title_co,
            asymmetric=False,
            bg_blk=False,
        )

# Unthreshold surface maps
if unthr_surf:
    # Unthreshold configuration
    map_plot_dir = opj(plot_dir, con, "unthr")
    # Only need one contrast to see both side
    tmap_path = opj(sec_dir, con, f"{con}_vox_tstat_c1.nii")
    os.makedirs(map_plot_dir, exist_ok=True)

    # Load and convert unthreshold T map into surface
    stat_img, fs_meshes, fs_sulcal = trans_surf(tmap_path)

    for hemi in ["left", "right"]:
        for view in ["medial", "lateral"]:
            fig = plt.figure(figsize=(fs_surf))

            plot_surf_stat_map(
                stat_map=stat_img,
                view=view,
                hemi=hemi,
                vmax=vmax,
                vmin=vmin,
                # title = f"surface {hemi} mesh",
                surf_mesh=fs_meshes[mesh_plot],
                bg_map=fs_sulcal,
                colorbar=False,
                threshold=0,
                symmetric_cbar=True,
                cmap=cmap,
                figure=fig,
            )
            opath = opj(map_plot_dir, f"{con}_tmap_hemi-{hemi}_view-{view}_unthreshold.png")
            fig.savefig(opath, transparent=True, dpi=300)
            plt.close()
