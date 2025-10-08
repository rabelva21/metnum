import numpy as np
try:
    import pandas as pd
except Exception:
    # Minimal fallback for pandas.DataFrame used only for simple string output in this script.
    import types

    class DataFrame:
        def __init__(self, data):
            self._data = list(data)
            self.columns = list(self._data[0].keys()) if self._data else []

        def _format_val(self, v):
            if v is None:
                return ""
            if isinstance(v, float):
                return f"{v:.6f}"
            return str(v)

        def to_string(self, index=False):
            if not self._data:
                return ""
            # prepare header and rows
            headers = [str(c) for c in self.columns]
            rows = [[self._format_val(row.get(c, "")) for c in self.columns] for row in self._data]
            cols = [ [h] + [r[i] for r in rows] for i,h in enumerate(headers) ]
            widths = [max(len(item) for item in col) for col in cols]
            header_line = "  ".join(h.ljust(w) for h,w in zip(headers, widths))
            lines = [header_line]
            for r in rows:
                line = "  ".join(str(val).ljust(w) for val,w in zip(r, widths))
                lines.append(line)
            return "\n".join(lines)

        def head(self, n):
            return DataFrame(self._data[:n])

        def tail(self, n):
            return DataFrame(self._data[-n:])

    pd = types.SimpleNamespace(DataFrame=DataFrame)

# Sistem persamaan:
# f1(x,y) = x^2 + xy - 10 = 0
# f2(x,y) = y + 3xy^2 - 57 = 0

# Parameter
x0, y0 = 1.5, 3.5
epsilon = 0.000001
max_iter = 100

print("="*80)
print("SISTEM PERSAMAAN NONLINEAR - NIM terakhir: 61")
print("="*80)
print(f"f1(x,y) = x² + xy - 10 = 0")
print(f"f2(x,y) = y + 3xy² - 57 = 0")
print(f"\nTebakan awal: x0 = {x0}, y0 = {y0}")
print(f"Epsilon: {epsilon}")
print("="*80)

# ==================== METODE 1: ITERASI JACOBI ====================
print("\n\n1. METODE ITERASI JACOBI (g1A dan g2A)")
print("   Fungsi iterasi:")
print("   g1A: x_r+1 = (10 - x_r²) / y_r")
print("   g2A: y_r+1 = (57 - y_r) / (3x_r²)")
print("-"*80)

def g1A_jacobi(x, y):
    return (10 - x**2) / y

def g2A_jacobi(x, y):
    return (57 - y) / (3 * x**2)

x, y = x0, y0
results_jacobi = []
jacobi_converged = False

for i in range(max_iter):
    try:
        x_new = g1A_jacobi(x, y)
        y_new = g2A_jacobi(x, y)
        
        delta_x = abs(x_new - x)
        delta_y = abs(y_new - y)
        
        results_jacobi.append({
            'Iterasi': i,
            'x': x,
            'y': y,
            'delta_x': delta_x,
            'delta_y': delta_y
        })
        
        if delta_x < epsilon and delta_y < epsilon:
            # simpan satu baris akhir yang berisi solusi terakhir (Iterasi disimpan 1-based untuk tampilan)
            results_jacobi.append({
                'Iterasi': i+1,
                'x': x_new,
                'y': y_new,
                'delta_x': delta_x,
                'delta_y': delta_y
            })
            jacobi_converged = True
            break
        
        x, y = x_new, y_new
    except Exception:
        break

# Pretty-print tabel iterasi: tampilkan Iterasi sebagai 1-based, kolom rapi dan 6 desimal
def _print_iterations_table(rows, max_rows=25):
    if not rows:
        print("(Tidak ada iterasi untuk metode ini)")
        return
    disp = []
    for r in rows:
        disp.append({
            'Iter': r['Iterasi'] + 1,  # tampilkan 1-based
            'x': r['x'],
            'y': r['y'],
            'Δx': r['delta_x'],
            'Δy': r['delta_y']
        })

    df = pd.DataFrame(disp)

    # Jika terlalu banyak baris, tampilkan kepala dan ekor
    if len(disp) <= max_rows:
        print(df.to_string(index=False))
    else:
        print(df.head(10).to_string(index=False))
        print("...")
        print(df.tail(5).to_string(index=False))

_print_iterations_table(results_jacobi)

if jacobi_converged and len(results_jacobi) > 0:
    final = results_jacobi[-1]
    # final['Iterasi'] sudah disimpan sebagai 1-based ketika menambahkan baris akhir
    print(f"\n✓ Konvergen pada iterasi {final['Iterasi']}")
    print(f"✓ Solusi: x = {final['x']:.6f}, y = {final['y']:.6f}")
else:
    print("\n✗ DIVERGEN atau tidak konvergen dalam batas iterasi!")

# ==================== METODE 2: ITERASI SEIDEL ====================
print("\n\n2. METODE ITERASI SEIDEL (g1A dan g2B)")
print("   Fungsi iterasi:")
print("   g1A: x_r+1 = (10 - x_r²) / y_r")
print("   g2B: y_r+1 = √((57 - y_r) / (3x_r+1))  [menggunakan x baru]")
print("-"*80)

def g1A_seidel(x, y):
    return (10 - x**2) / y

def g2B_seidel(x_new, y):
    value = (57 - y) / (3 * x_new)
    if value < 0:
        return None
    return np.sqrt(value)

x, y = x0, y0
results_seidel = []
seidel_converged = False

for i in range(max_iter):
    try:
        x_new = g1A_seidel(x, y)
        y_new = g2B_seidel(x_new, y)
        
        if y_new is None:
            print(f"✗ DIVERGEN pada iterasi {i} - akar negatif!")
            break
        
        delta_x = abs(x_new - x)
        delta_y = abs(y_new - y)
        
        results_seidel.append({
            'Iterasi': i,
            'x': x,
            'y': y,
            'delta_x': delta_x,
            'delta_y': delta_y
        })
        
        if delta_x < epsilon and delta_y < epsilon:
            results_seidel.append({
                'Iterasi': i+1,
                'x': x_new,
                'y': y_new,
                'delta_x': delta_x,
                'delta_y': delta_y
            })
            seidel_converged = True
            break
        
        x, y = x_new, y_new
    except:
        break

if len(results_seidel) > 0:
    df_seidel = pd.DataFrame(results_seidel)
    if len(results_seidel) <= 20:
        print(df_seidel.to_string(index=False))
    else:
        print(df_seidel.head(10).to_string(index=False))
        print("...")
        print(df_seidel.tail(5).to_string(index=False))
    
    if seidel_converged:
        print(f"\n✓ Konvergen pada iterasi {len(results_seidel)-1}")
        print(f"✓ Solusi: x = {results_seidel[-1]['x']:.6f}, y = {results_seidel[-1]['y']:.6f}")
    else:
        print("\n✗ Tidak konvergen dalam batas iterasi!")

# ==================== METODE 3: NEWTON-RAPHSON ====================
print("\n\n3. METODE NEWTON-RAPHSON")
print("-"*80)

def f1(x, y):
    return x**2 + x*y - 10

def f2(x, y):
    return y + 3*x*y**2 - 57

def df1_dx(x, y):
    return 2*x + y

def df1_dy(x, y):
    return x

def df2_dx(x, y):
    return 3*y**2

def df2_dy(x, y):
    return 1 + 6*x*y

x, y = x0, y0
results_nr = []
nr_converged = False

for i in range(max_iter):
    u = f1(x, y)
    v = f2(x, y)
    
    du_dx = df1_dx(x, y)
    du_dy = df1_dy(x, y)
    dv_dx = df2_dx(x, y)
    dv_dy = df2_dy(x, y)
    
    det = du_dx * dv_dy - du_dy * dv_dx
    
    if abs(det) < 1e-10:
        print("✗ Determinan Jacobi mendekati nol!")
        break
    
    x_new = x - (u * dv_dy - v * du_dy) / det
    y_new = y + (u * dv_dx - v * du_dx) / det
    
    delta_x = abs(x_new - x)
    delta_y = abs(y_new - y)
    
    results_nr.append({
        'Iterasi': i,
        'x': x,
        'y': y,
        'f1(x,y)': u,
        'f2(x,y)': v,
        'delta_x': delta_x,
        'delta_y': delta_y
    })
    
    if delta_x < epsilon and delta_y < epsilon:
        results_nr.append({
            'Iterasi': i+1,
            'x': x_new,
            'y': y_new,
            'f1(x,y)': f1(x_new, y_new),
            'f2(x,y)': f2(x_new, y_new),
            'delta_x': delta_x,
            'delta_y': delta_y
        })
        nr_converged = True
        break
    
    x, y = x_new, y_new

df_nr = pd.DataFrame(results_nr)
print(df_nr.to_string(index=False))

if nr_converged:
    print(f"\n✓ Konvergen pada iterasi {len(results_nr)-1}")
    print(f"✓ Solusi: x = {results_nr[-1]['x']:.6f}, y = {results_nr[-1]['y']:.6f}")
else:
    print("\n✗ Tidak konvergen dalam batas iterasi!")

# ==================== METODE 4: SECANT ====================
print("\n\n4. METODE SECANT")
print("-"*80)

# Inisialisasi dengan tiga titik untuk aproksimasi yang lebih baik
x, y = x0, y0
results_secant = []
secant_converged = False

# Simpan history untuk aproksimasi turunan
h = 0.0001  # Step size kecil untuk aproksimasi

for i in range(max_iter):
    f1_curr = f1(x, y)
    f2_curr = f2(x, y)
    
    # Aproksimasi turunan parsial dengan finite difference
    f1_x_plus = f1(x + h, y)
    f1_y_plus = f1(x, y + h)
    f2_x_plus = f2(x + h, y)
    f2_y_plus = f2(x, y + h)
    
    df1_dx_approx = (f1_x_plus - f1_curr) / h
    df1_dy_approx = (f1_y_plus - f1_curr) / h
    df2_dx_approx = (f2_x_plus - f2_curr) / h
    df2_dy_approx = (f2_y_plus - f2_curr) / h
    
    det = df1_dx_approx * df2_dy_approx - df1_dy_approx * df2_dx_approx
    
    if abs(det) < 1e-10:
        print("✗ Determinan aproksimasi mendekati nol!")
        break
    
    x_new = x - (f1_curr * df2_dy_approx - f2_curr * df1_dy_approx) / det
    y_new = y + (f1_curr * df2_dx_approx - f2_curr * df1_dx_approx) / det
    
    delta_x = abs(x_new - x)
    delta_y = abs(y_new - y)
    
    results_secant.append({
        'Iterasi': i,
        'x': x,
        'y': y,
        'f1(x,y)': f1_curr,
        'f2(x,y)': f2_curr,
        'delta_x': delta_x,
        'delta_y': delta_y
    })
    
    if delta_x < epsilon and delta_y < epsilon:
        results_secant.append({
            'Iterasi': i+1,
            'x': x_new,
            'y': y_new,
            'f1(x,y)': f1(x_new, y_new),
            'f2(x,y)': f2(x_new, y_new),
            'delta_x': delta_x,
            'delta_y': delta_y
        })
        secant_converged = True
        break
    
    x, y = x_new, y_new

df_secant = pd.DataFrame(results_secant)
if len(results_secant) <= 20:
    print(df_secant.to_string(index=False))
else:
    print(df_secant.head(10).to_string(index=False))
    print("...")
    print(df_secant.tail(5).to_string(index=False))

if secant_converged:
    print(f"\n✓ Konvergen pada iterasi {len(results_secant)-1}")
    print(f"✓ Solusi: x = {results_secant[-1]['x']:.6f}, y = {results_secant[-1]['y']:.6f}")
else:
    print("\n✗ Tidak konvergen dalam batas iterasi!")

# ==================== RINGKASAN ====================
print("\n\n" + "="*80)
print("RINGKASAN HASIL")
print("="*80)
print(f"{'Metode':<30} {'Iterasi':<10} {'x':<12} {'y':<12} {'Status'}")
print("-"*80)

if jacobi_converged and len(results_jacobi) > 0:
    print(f"{'Iterasi Jacobi (g1A, g2A)':<30} {len(results_jacobi)-1:<10} {results_jacobi[-1]['x']:<12.6f} {results_jacobi[-1]['y']:<12.6f} {'Konvergen'}")
else:
    print(f"{'Iterasi Jacobi (g1A, g2A)':<30} {'-':<10} {'-':<12} {'-':<12} {'Divergen'}")

if seidel_converged and len(results_seidel) > 0:
    print(f"{'Iterasi Seidel (g1A, g2B)':<30} {len(results_seidel)-1:<10} {results_seidel[-1]['x']:<12.6f} {results_seidel[-1]['y']:<12.6f} {'Konvergen'}")
else:
    print(f"{'Iterasi Seidel (g1A, g2B)':<30} {'-':<10} {'-':<12} {'-':<12} {'Divergen'}")

if nr_converged and len(results_nr) > 0:
    print(f"{'Newton-Raphson':<30} {len(results_nr)-1:<10} {results_nr[-1]['x']:<12.6f} {results_nr[-1]['y']:<12.6f} {'Konvergen'}")
else:
    print(f"{'Newton-Raphson':<30} {'-':<10} {'-':<12} {'-':<12} {'Divergen'}")

if secant_converged and len(results_secant) > 0:
    print(f"{'Secant':<30} {len(results_secant)-1:<10} {results_secant[-1]['x']:<12.6f} {results_secant[-1]['y']:<12.6f} {'Konvergen'}")
else:
    print(f"{'Secant':<30} {'-':<10} {'-':<12} {'-':<12} {'Divergen'}")

print("="*80)

# ==================== VERIFIKASI SOLUSI ====================
print("\n\nVERIFIKASI SOLUSI")
print("="*80)

if nr_converged:
    x_sol, y_sol = results_nr[-1]['x'], results_nr[-1]['y']
    print(f"Menggunakan solusi Newton-Raphson: x = {x_sol:.6f}, y = {y_sol:.6f}")
    print(f"\nSubstitusi ke persamaan asli:")
    print(f"f1({x_sol:.6f}, {y_sol:.6f}) = {f1(x_sol, y_sol):.10f} ≈ 0")
    print(f"f2({x_sol:.6f}, {y_sol:.6f}) = {f2(x_sol, y_sol):.10f} ≈ 0")
    print("\n✓ Solusi valid!")
print("="*80)