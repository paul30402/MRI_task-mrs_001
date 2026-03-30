# Module import
import nibabel as nib

# Function import
from os.path import join as opj
import matplotlib.pyplot as plt
# Surface plot
from nilearn.datasets import load_fsaverage, load_fsaverage_data
from nilearn.plotting import plot_surf_stat_map

def gene_masked_img(thresh, pmap_path):
    """Applied threshold to P value
    args:
        thresh      : Threshold (log P)
        pamp_path  : P value maps path
    return:
        mask : masked bolean matrix in int
    """
    # Masked w/ pmap
    pmap_img = nib.load(pmap_path)
    pmap_mat = pmap_img.get_fdata().astype(float)
    mask_mat = pmap_mat > float(thresh)
    mask = mask_mat.astype(int)
    return mask

def create_stat_mask(thresh, pmap, tmap, opaths):
    """Geneate threshold T statistic maps
    Applied P threshold to .
    args:
        thresh  : Threshold (log P)
        pamp    : P value maps path
        tmap    : T statistic maps path
        opaths  : List of two output paths, 1. binarized, 2. Masked stats map
    """
    # Gene mask
    mask = gene_masked_img(thresh, pmap)
    mask_mat = mask.astype(bool)

    # Applied threshold to masked to T statistic
    tmap_img = nib.load(tmap)
    tmap_mat = tmap_img.get_fdata()
    header = tmap_img.header
    affine = tmap_img.affine
    tmap_mat[~mask_mat] = 0
    maps = [mask, tmap_mat]

    # Save the new file out
    for map, opath in zip(maps, opaths):
        img = nib.Nifti1Image(map, header = header, affine = affine)
        nib.save(img, opath)

def create_stat_two_tail_mask(thresh, pmap, tmap, opaths):
    """Geneate threshold T statistic maps
    Applied P threshold to .
    args:
        thresh  : Threshold (log P)
        pamp    : P value maps path
        tmap    : T statistic maps path
        opaths  : List of two output paths, 1. binarized, 2. Masked stats map
    """
    # Combine image
    mask = gene_masked_img(thresh, pmap)
    mask_mat = mask.astype(bool)

    # Applied threshold to masked to T statistic
    tmap_img = nib.load(tmap)
    tmap_mat = tmap_img.get_fdata()
    header = tmap_img.header
    affine = tmap_img.affine
    tmap_mat[~mask_mat] = 0
    maps = [mask_mat, tmap_mat]

    # Save the new file out
    for map, opath in zip(maps, opaths):
        img = nib.Nifti1Image(map, header = header, affine = affine)
        nib.save(img, opath)

def create_stats_mask(thresh, pmaps, tmaps, opaths):
    """Geneate threshold T statistic maps
    Applied P threshold and combine two separate contrast image to mask out
    given image.
    args:
        thresh  : Threshold (log P)
        pamps   : List of two contrast P value maps path
        tmaps   : List of two T statistic maps path
        opaths  : List of two output paths, 1. binarized, 2. Masked stats map
    """
    masks = []
    # Combine image
    for i in range(len(pmaps)):
        pmap_path = pmaps[i]
        tmap_path = tmaps[i]
        mask = gene_masked_img(thresh, pmap_path)
        masks.append(mask)

    added_mask = masks[0] + masks[1]
    mask_mat = added_mask.astype(bool)

    # Applied threshold to masked to T statistic
    tmap_img = nib.load(tmaps[0])
    tmap_mat = tmap_img.get_fdata()
    header = tmap_img.header
    affine = tmap_img.affine
    tmap_mat[~mask_mat] = 0
    maps = [added_mask, tmap_mat]

    # Save the new file out
    for map, opath in zip(maps, opaths):
        img = nib.Nifti1Image(map, header = header, affine = affine)
        nib.save(img, opath)

def trans_surf(stat_path, fs_map_n="fsaverage", mesh_plot="inflated"):
    """Transformed input statistical map input surface matrix
    args:
        stat_path   : Path of volumn statistical map of nifti file.
        fs_map_n    : Template names to transformed to.
        mesh_plot   : Mesh style to transformed into for plotting.
    """
    from nilearn import datasets, surface

    # Surface tranformed configuration
    trans_mesh = "pial"

    # Loading mesh
    mask_img = nib.load(stat_path)
    fs_map = datasets.fetch_surf_fsaverage(fs_map_n)
    fs_meshes = load_fsaverage(mesh=fs_map_n)
    fs_sulcal = load_fsaverage_data(mesh = fs_map_n,
                                    data_type = "sulcal",
                                    mesh_type = mesh_plot,)
    # Transformed statistic volumn map to surface space
    stat_img = surface.SurfaceImage.from_volume(mesh = fs_meshes[trans_mesh],
                                                volume_img = mask_img,)
    return stat_img, fs_meshes, fs_sulcal
