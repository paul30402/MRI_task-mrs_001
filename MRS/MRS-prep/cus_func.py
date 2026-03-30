import numpy as np
import matplotlib.pyplot as plt
#import hypothesize as wrs

def ld2rec(lds):
    """List Dictionary to numpy's rec-array
    Take a loose list of dictionaries, and turn them into a recarray with
    fields defined as 'object' for clarity.

    lds : list of dictionaries

    @author Eric Cousineau <eacousineau@gmail.com>
    @note xref: http://docs.scipy.org/doc/numpy/reference/generated/numpy.core.records.fromrecords.html
    """
    # Collect the unique fields
    fields_raw = []
    for d in lds:
        fields_raw += d.keys()
    fields = set(fields_raw)

    # Get value sets, replacing empty fields with 'None'
    rec_l = []
    for d in lds:
        v = [d.get(f, None) for f in fields]
        rec_l.append(v)

    # Construct the np.recarray
    return np.core.records.fromrecords(rec_l, names=','.join(fields))

def dict2rc(d):
    fields = set(d.keys())
    rec_l = [d.get(f, None) for f in fields]
    rec_t = np.array(rec_l).T
    # Get values
    return np.core.records.fromrecords(rec_t, names=','.join(fields))

def adjacent_values(vals, q1, q3):
    upper_adjacent_value = q3 + (q3 - q1) * 1.5
    upper_adjacent_value = np.clip(upper_adjacent_value, q3, vals[-1])

    lower_adjacent_value = q1 - (q3 - q1) * 1.5
    lower_adjacent_value = np.clip(lower_adjacent_value, vals[0], q1)
    return lower_adjacent_value, upper_adjacent_value


def set_axis_style(ax, labels):
    ax.get_xaxis().set_tick_params(direction='out')
    ax.xaxis.set_ticks_position('bottom')
    ax.set_xticks(np.arange(1, len(labels) + 1))
    ax.set_xticklabels(labels)
    ax.set_xlim(0.25, len(labels) + 0.75)
    #ax.set_xlabel('Sample name')

def sem_values(arr, comp_i, comp_n='', title= '', plot=False):
    index = np.unique(arr[comp_i])
    #arr_mean = [arr[arr[comp_i]==i]['rt'].mean() for i in index]
    #arr_mean = [arr[arr[comp_i]==i]['rt'].mean() for i in index]
    arr_mean = [wrs.utilities.trim_mean(arr[arr[comp_i]==i]['rt'], 0.2) for i in index]

    arr_std = [arr[arr[comp_i]==i]['rt'].std() for i in index]
    arr_sqrt = [np.sqrt(arr[arr[comp_i]==i]['rt'].shape[0]) for i in index]
    #arr_sem = [arr[arr[comp_i]==i]['rt'].std()/np.sqrt(arr[arr[comp_i]==i]['rt'].shape[0]) for i in index ]
    arr_sem = [wrs.utilities.trimse(arr[arr[comp_i]==i]['rt'], 0.2) for i in index ]

    arr_2sem = [2*arr[arr[comp_i]==i]['rt'].std()/np.sqrt(arr[arr[comp_i]==i]['rt'].shape[0]) for i in index ]
    arr_index = [arr[(arr[comp_i]==i)]['rt'].shape[0] for i in index]

    # Plot the graph with Standard Error Bar
    if plot:
        fig, ax = plt.subplots(figsize=(22,10),nrows=1, ncols=1, sharex=True)
        #ax.errorbar(trial_i, t2t_arr_mean, yerr=t2t_arr_2sem)
        ax.errorbar(index, arr_mean, yerr=arr_sem)

        ax.set_title(title,fontsize=20)
        plt.xticks(np.arange(0, len(index), step = 1))
        plt.ylabel('second (s)\n',fontsize=12)
        plt.xlabel(f'\n{comp_n}',fontsize=12)
        ax.yaxis.grid()

        return fig
    else:
        return (index, arr_mean, arr_sem, arr_index)


def cus_label(mat, cis, ciis, xlab_i):
    labels = [xlab_i]
    for i, ci, cii in zip(mat, cis, ciis):
        try:
            fn = f"{i+1}\n\n{ci}\n{cii}"
        except TypeError:
            fn = f"{i}\n\n{ci}\n{cii}"
        labels.append(fn)
    return labels

def t2t_mat(arr, comp_i, vt, tc):
    """Trial to Trial matrix generation
    """
    comp_range = np.unique(arr[comp_i])

    ass_error = False
    if vt == 't2t':
        cond = tc.split('_')[1]
        tri_type = tc.split('_')[0]
    else:
        ass_error = True
        cond = tc

    mean = np.array([arr[(arr[comp_i]==i)&(arr[vt] == tc)]['rt'].mean() for i in comp_range])
    trim_mean =  np.array([wrs.utilities.trim_mean(arr[(arr[comp_i]==i)&(arr[vt] == tc)]['rt'], 0.2) for i in comp_range])
    median = np.array([np.median(arr[(arr[comp_i]==i)&(arr[vt] == tc)]['rt']) for i in comp_range])
    index = np.array([ tc for i in range(mean.shape[0])])

    if ass_error:
        ti = np.array([ cond for i in range(mean.shape[0])])
        return (mean, trim_mean, median, index, ti)
    else:
        ti = np.array([ cond for i in range(mean.shape[0])])
        t2t = np.array([ tri_type for i in range(mean.shape[0])])
        return (mean, trim_mean, median, index, ti, t2t)
