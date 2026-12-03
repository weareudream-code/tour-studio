"""Pick the fastest Cycles device: Metal (Apple Silicon), OptiX/CUDA (NVIDIA), else CPU. Override with CYCLES_DEVICE=CPU."""
import bpy, os
def use_best_device(sc):
    if os.environ.get('CYCLES_DEVICE', '').upper() == 'CPU':
        sc.cycles.device = 'CPU'; return 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == kind]
                if devs:
                    for d in prefs.devices: d.use = d.type in (kind, 'CPU') if kind == 'METAL' else d.type == kind
                    sc.cycles.device = 'GPU'; print('Cycles device:', kind, flush=True); return kind
            except Exception: pass
    except Exception: pass
    sc.cycles.device = 'CPU'; print('Cycles device: CPU', flush=True); return 'CPU'
