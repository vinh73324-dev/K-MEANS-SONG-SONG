"""Tổng hợp số đo K-means và tích vô hướng từ các CSV trong results/.

Chạy tại thư mục gốc dự án. Biểu đồ được ghi vào plots/, bảng chỉ số
và báo cáo Markdown được ghi vào results/.
"""
import os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import re
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Cấu hình thẩm mỹ chung cho biểu đồ báo cáo
plt.rcParams.update({
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "legend.fontsize": 9.5,
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.45
})

RESULTS_DIR = "results"
SWEEP_CSV = os.path.join(RESULTS_DIR, "kmeans_sweep_results.csv")
SWEEP_SAMPLES_DIR = os.path.join(RESULTS_DIR, "kmeans_sweep_samples")
SAMPLES_DIR = SWEEP_SAMPLES_DIR if os.path.isfile(SWEEP_CSV) else os.path.join(RESULTS_DIR, "samples")
KMEANS_N_ORDER = ["n_10000", "base", "n_1000000"]
KMEANS_N_LABELS = {"n_10000": "N = 10.000", "base": "N = 100.000", "n_1000000": "N = 1.000.000"}
PLOTS_DIR   = "plots"
os.makedirs(PLOTS_DIR, exist_ok=True)

SIZE_ORDER = ["small", "medium", "large"]


def compute_speedup_efficiency(df: pd.DataFrame, group_cols: list):
    """Tính Speedup và Efficiency cho từng cấu hình trong bảng số đo df.

    group_cols xác định bộ dữ liệu dùng chung giữa hai phiên bản.
    Trả về bảng trung vị kèm min–max và bảng chỉ số của các cấu hình OpenMP.
    Mỗi cấu hình phải có năm mã lượt chạy riêng biệt và đủ năm tổng thời gian.
    """
    keys = group_cols + ["mode", "threads"]
    agg_cols = [c for c in ["io_time", "init_time", "compute_time", "total_time"] if c in df.columns]
    runs = df.groupby(keys, observed=True)
    invalid = (runs.size() != 5) | (runs["run_id"].nunique() != 5) | (runs["total_time"].count() != 5)
    if invalid.any():
        raise ValueError(f"Cần đủ 5 lần chạy riêng biệt và có tổng thời gian cho mỗi cấu hình. Cấu hình chưa đạt gồm {invalid[invalid].index.tolist()}")
    grouped = runs[agg_cols].median()
    grouped["min_time"] = runs["total_time"].min()
    grouped["max_time"] = runs["total_time"].max()
    grouped = grouped.reset_index()

    # Mỗi bộ dữ liệu dùng trung vị total_time của bản tuần tự làm mốc.
    seq_df = grouped[grouped["mode"] == "sequential"][group_cols + ["total_time"]].rename(
        columns={"total_time": "seq_total_time"}
    )
    par_df = grouped[grouped["mode"] == "parallel"].copy()

    merged = pd.merge(par_df, seq_df, on=group_cols, how="inner")
    merged["speedup_total"]      = merged["seq_total_time"].where(merged["seq_total_time"] > 0) / merged["total_time"].where(merged["total_time"] > 0)
    merged["efficiency_total"] = merged["speedup_total"] / merged["threads"]
    missing = merged["speedup_total"].isna()
    if missing.any():
        print("[CẢNH BÁO] Tổng thời gian trung vị không dương ở các cấu hình sau, nên không tính được hệ số tăng tốc.",
              merged.loc[missing, group_cols + ["threads"]].to_dict("records"))
    return grouped, merged


def plot_kmeans_performance(csv_path: str):
    """Vẽ hệ số tăng tốc, hiệu suất song song và các thành phần thời gian chạy K-means."""
    if not os.path.exists(csv_path):
        print(f"[BỎ QUA] Không tìm thấy {csv_path}")
        return

    df = pd.read_csv(csv_path)
    sweep = df["size_label"].isin(KMEANS_N_ORDER).any()
    size_order = KMEANS_N_ORDER if sweep else SIZE_ORDER
    grouped, perf_df = compute_speedup_efficiency(df, ["data_type", "size_label"])

    # Lưu bảng tổng hợp số liệu trung vị để tiện đưa vào báo cáo
    perf_df.to_csv(os.path.join(RESULTS_DIR, "summary_kmeans_metrics.csv"), index=False, na_rep="N/A")

    # Bảng CSV chứa đủ N, D, K. Đường theo số luồng chỉ dùng ba mức N.
    if sweep:
        perf_df = perf_df[perf_df["size_label"].isin(size_order)]
    data_types   = sorted(perf_df["data_type"].unique())
    sizes        = [s for s in size_order if s in perf_df["size_label"].unique()]
    threads_vals = sorted(perf_df["threads"].unique())

    # --------------------------------------------------------------------------
    # 1. Hệ số tăng tốc theo số luồng, tính trên tổng thời gian
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, len(data_types), figsize=(5.8 * len(data_types), 4.6), sharey=True)
    if len(data_types) == 1:
        axes = [axes]

    for ax, dtype in zip(axes, data_types):
        sub = perf_df[perf_df["data_type"] == dtype].sort_values("threads")
        ax.plot(threads_vals, threads_vals, "k--", linewidth=1.2, alpha=0.75, label="Lý tưởng ($S_p = p$)")

        for size in sizes:
            s_df = sub[sub["size_label"] == size]
            if not s_df.empty:
                ax.plot(s_df["threads"], s_df["speedup_total"], marker="o", linewidth=2, label=KMEANS_N_LABELS.get(size, f"Quy mô {size}"))

        ax.set_title(f"Speedup K-means ({dtype})")
        ax.set_xlabel("Số luồng")
        ax.set_xticks(threads_vals)
        ax.set_xticklabels([str(int(t)) for t in threads_vals])
        if ax == axes[0]:
            ax.set_ylabel("Speedup theo tổng thời gian")
        ax.legend(loc="upper left")

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "kmeans_speedup.png"))
    plt.close()

    # --------------------------------------------------------------------------
    # 2. Hiệu suất song song theo số luồng, tính trên tổng thời gian
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, len(data_types), figsize=(5.8 * len(data_types), 4.6), sharey=True)
    if len(data_types) == 1:
        axes = [axes]

    for ax, dtype in zip(axes, data_types):
        sub = perf_df[perf_df["data_type"] == dtype].sort_values("threads")
        ax.axhline(1.0, color="k", linestyle="--", linewidth=1.2, alpha=0.75, label="Lý tưởng (100%)")

        for size in sizes:
            s_df = sub[sub["size_label"] == size]
            if not s_df.empty:
                ax.plot(s_df["threads"], s_df["efficiency_total"], marker="s", linewidth=2, label=KMEANS_N_LABELS.get(size, f"Quy mô {size}"))

        ax.set_title(f"Efficiency K-means ({dtype})")
        ax.set_xlabel("Số luồng")
        ax.set_xticks(threads_vals)
        ax.set_xticklabels([str(int(t)) for t in threads_vals])
        ax.set_ylim(bottom=0, top=max(1.15, 1.1 * perf_df["efficiency_total"].max()))
        if ax == axes[0]:
            ax.set_ylabel("Efficiency theo tổng thời gian")
        ax.legend(loc="upper right")

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "kmeans_efficiency.png"))
    plt.close()

    # --------------------------------------------------------------------------
    # 3. Biểu đồ cột chồng cho thời gian đọc dữ liệu, khởi tạo và tính toán
    # --------------------------------------------------------------------------
    target_size = sizes[-1]
    target_dtype = "blobs" if "blobs" in data_types else data_types[0]
    sub_bar = grouped[(grouped["data_type"] == target_dtype) & (grouped["size_label"] == target_size)].copy()
    sub_bar["label"] = sub_bar.apply(
        lambda r: "Tuần tự" if r["mode"] == "sequential" else f"{int(r['threads'])} luồng", axis=1
    )
    sub_bar = sub_bar.sort_values(["mode", "threads"], ascending=[False, True])

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = np.arange(len(sub_bar))
    ax.bar(x, sub_bar["io_time"], width=0.55, label="Đọc dữ liệu CSV", color="#4C72B0")
    ax.bar(x, sub_bar["init_time"], width=0.55, bottom=sub_bar["io_time"], label="Khởi tạo", color="#DD8452")
    ax.bar(x, sub_bar["compute_time"], width=0.55, bottom=sub_bar["io_time"] + sub_bar["init_time"],
           label="Tính toán K-means", color="#55A868")

    ax.set_title(f"Thời gian thực thi K-means ({target_dtype}, {KMEANS_N_LABELS.get(target_size, target_size)})")
    ax.set_xticks(x)
    ax.set_xticklabels(sub_bar["label"])
    ax.set_ylabel("Thời gian trung vị (giây)")
    ax.legend()

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "kmeans_time_breakdown.png"))
    plt.close()
    print("Đã xuất các biểu đồ hiệu năng K-means và bảng summary_kmeans_metrics.csv.")


def parse_sample_file(fpath: str):
    """Đọc hai phần CENTROID và LABELS do chương trình C ghi.

    Trả về hai mảng gồm mã tâm kèm tọa độ và các cặp mã điểm, mã cụm.
    Mã điểm là chỉ số hàng trong ma trận tọa độ đầu vào, tính từ 0.
    """
    with open(fpath, encoding="utf-8") as f:
        if not f.readline().startswith("# CENTROID"):
            raise ValueError(f"Thiếu tiêu đề CENTROID trong tệp {fpath}")
        rows = []
        for line in f:
            if line.startswith("# LABELS"):
                break
            if line.strip():
                rows.append(line)
        else:
            raise ValueError(f"Thiếu tiêu đề LABELS trong tệp {fpath}")
        centroids = np.loadtxt(rows, delimiter=",", ndmin=2)
        assignments = np.loadtxt(f, delimiter=",", dtype=int, ndmin=2)
    return centroids, assignments


def plot_kmeans_clusters():
    """Vẽ biểu đồ phân cụm từ tệp mẫu để đối chiếu kết quả tuần tự và song song."""
    seq_samples = sorted(glob.glob(os.path.join(SAMPLES_DIR, "sample_seq_*.csv")))
    if not seq_samples and not os.path.isfile(SWEEP_CSV):
        seq_samples = sorted(glob.glob(os.path.join(RESULTS_DIR, "sample_seq_*.csv")))

    for seq_file in seq_samples:
        base = os.path.basename(seq_file)
        tag = base.replace("sample_seq_", "").replace(".csv", "")
        par_candidates = sorted(glob.glob(os.path.join(os.path.dirname(seq_file), f"sample_par_{tag}*.csv")))
        par_file = par_candidates[0] if par_candidates else None

        par_title = "Song song"
        if par_file:
            match_t = re.search(r"_(\d+)t\.csv$", os.path.basename(par_file))
            if match_t:
                par_title = f"Song song ({match_t.group(1)} luồng)"

        if tag == "blobs_d_2":
            data_file = "data/kmeans/sweep/d/d_2.csv"
        else:
            dtype, size = tag.rsplit("_", 1)
            data_file = os.path.join("data", "kmeans", dtype, f"{size}.csv")
        try:
            with open(data_file, encoding="utf-8") as f:
                n, d, k = map(int, f.readline().split(","))
                xy = np.loadtxt(f, delimiter=",", usecols=(0, 1), ndmin=2)
            if d < 2 or len(xy) != n:
                raise ValueError(f"Kích thước dữ liệu không hợp lệ trong tệp {data_file}")

            panels = []
            for path, title in [(seq_file, "Tuần tự"), (par_file, par_title)]:
                if not path:
                    continue
                centers, pairs = parse_sample_file(path)
                if (centers.shape != (k, d + 1) or pairs.shape[1] != 2
                        or not len(pairs) or np.any(pairs < 0)
                        or np.any(pairs[:, 0] >= n) or np.any(pairs[:, 1] >= k)):
                    raise ValueError(f"Tâm cụm hoặc nhãn cụm không hợp lệ trong tệp {path}")
                panels.append((title, centers, pairs))
        except (OSError, ValueError) as exc:
            print(f"[CẢNH BÁO] Không thể vẽ biểu đồ cho {tag}. {exc}")
            continue

        fig, axes = plt.subplots(1, len(panels), figsize=(6 * len(panels), 5),
                                 sharex=True, sharey=True, squeeze=False)
        for ax, (title_prefix, centers, pairs) in zip(axes[0], panels):
            # Dùng mã điểm trong mục LABELS để tra tọa độ từ dữ liệu đầu vào.
            px, py = xy[pairs[:, 0]].T
            cx, cy = centers[:, 1:3].T
            ax.scatter(px, py, c=pairs[:, 1], cmap="tab10", vmin=0, vmax=max(k - 1, 1),
                       s=8, alpha=0.55, linewidths=0)
            ax.set_aspect("equal", adjustable="box")
            ax.scatter(cx, cy, c="black", marker="X", s=150,
                       edgecolors="white", linewidths=1.3, zorder=5, label="Tâm cụm")

            ax.set_title(f"{title_prefix} • Blobs, D = 2" if tag == "blobs_d_2" else f"{title_prefix} - {tag}")
            ax.set_xlabel("Chiều 1 (X1)")
            ax.set_ylabel("Chiều 2 (X2)")
            ax.legend()

        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, f"clusters_{tag}.png"))
        plt.close()
        print(f"Đã xuất biểu đồ phân cụm tại plots/clusters_{tag}.png.")


def plot_dot_product_performance(csv_path: str):
    """Xuất bảng chỉ số và hai đồ thị Speedup, Efficiency theo độ dài vector."""
    if not os.path.exists(csv_path):
        print(f"[BỎ QUA] Không tìm thấy {csv_path}")
        return

    df = pd.read_csv(csv_path)
    df["size_label"] = pd.Categorical(df["size_label"], categories=SIZE_ORDER, ordered=True)
    _, perf_df = compute_speedup_efficiency(df, ["size_label"])

    perf_df.to_csv(os.path.join(RESULTS_DIR, "summary_dot_metrics.csv"), index=False, na_rep="N/A")

    sizes        = [s for s in SIZE_ORDER if s in perf_df["size_label"].unique()]
    threads_vals = sorted(perf_df["threads"].unique())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))

    # 1. Hệ số tăng tốc
    ax1.plot(threads_vals, threads_vals, "k--", linewidth=1.2, alpha=0.75, label="Lý tưởng ($S_p = p$)")
    for size in sizes:
        sub = perf_df[perf_df["size_label"] == size].sort_values("threads")
        ax1.plot(sub["threads"], sub["speedup_total"], marker="o", linewidth=2, label=f"N = {int(df.loc[df.size_label == size, 'n'].iloc[0]):,}")
    ax1.set_title("Tích vô hướng – Speedup")
    ax1.set_xlabel("Số luồng")
    ax1.set_ylabel("Speedup theo tổng thời gian")
    ax1.set_xticks(threads_vals)
    ax1.set_xticklabels([str(int(t)) for t in threads_vals])
    ax1.legend()

    # 2. Hiệu suất song song
    ax2.axhline(1.0, color="k", linestyle="--", linewidth=1.2, alpha=0.75, label="Lý tưởng (100%)")
    for size in sizes:
        sub = perf_df[perf_df["size_label"] == size].sort_values("threads")
        ax2.plot(sub["threads"], sub["efficiency_total"], marker="s", linewidth=2, label=f"N = {int(df.loc[df.size_label == size, 'n'].iloc[0]):,}")
    ax2.set_title("Tích vô hướng – Efficiency")
    ax2.set_xlabel("Số luồng")
    ax2.set_ylabel("Efficiency theo tổng thời gian")
    ax2.set_xticks(threads_vals)
    ax2.set_xticklabels([str(int(t)) for t in threads_vals])
    ax2.set_ylim(bottom=0, top=max(1.15, 1.1 * perf_df["efficiency_total"].max()))
    ax2.legend()

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "dot_product_speedup_efficiency.png"))
    plt.close()
    print("Đã xuất biểu đồ tích vô hướng và bảng summary_dot_metrics.csv.")



# Mỗi nhóm dùng chung cấu hình mốc 100.000 điểm, 5 chiều, 5 cụm.
SCENARIOS = [
    ("N", "Số điểm", KMEANS_N_ORDER, [10_000, 100_000, 1_000_000], "D = 5, K = 5"),
    ("D", "Số chiều", ["d_2", "base", "d_10"], [2, 5, 10], "N = 100.000, K = 5"),
    ("K", "Số cụm", ["k_3", "base", "k_10"], [3, 5, 10], "N = 100.000, D = 5"),
]


def plot_scenarios(grouped):
    """Đối chiếu thời gian tuần tự và OpenMP trên cùng tệp đầu vào."""
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.8))
    for ax, (symbol, title, labels, values, fixed) in zip(axes, SCENARIOS):
        x = np.arange(len(values))
        for mode, offset, color, name in [
            ("sequential", -0.19, "#34547A", "Tuần tự"),
            ("parallel", 0.19, "#119387", "OpenMP 16 luồng"),
        ]:
            rows = grouped[(grouped["mode"] == mode) & grouped.threads.isin([16] if mode == "parallel" else [1])]
            rows = rows.set_index("size_label").loc[labels]
            # Matplotlib nhận khoảng cách từ trung vị xuống min và lên max.
            errors = [rows.total_time - rows.min_time, rows.max_time - rows.total_time]
            ax.bar(x + offset, rows.total_time, width=0.36, color=color, label=name,
                   yerr=errors, capsize=3, error_kw={"elinewidth": 1})
        ax.set_xticks(x, [f"{v:,}".replace(",", ".") for v in values])
        ax.set_title(f"{title} ({symbol})")
        ax.set_xlabel(fixed)
        ax.set_ylabel("Tổng thời gian (s)")
        ax.set_axisbelow(True)
        ax.xaxis.grid(False)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False)
    fig.text(0.5, 0.015, "Cột biểu diễn trung vị của 5 lượt đo. Vạch dọc biểu diễn khoảng min–max.",
             ha="center")
    fig.tight_layout(rect=(0, 0.055, 1, 0.92))
    fig.savefig(os.path.join(PLOTS_DIR, "kmeans_ndk.png"))
    plt.close(fig)


def append_table(lines, grouped, labels, values, heading, all_threads=False):
    """Thêm bảng Markdown vào lines theo thứ tự các tệp trong labels.

    values cung cấp giá trị hiển thị dưới cột heading. Mặc định bảng so sánh
    bản tuần tự với 16 luồng. Bật all_threads để hiện đủ sáu mức OpenMP.
    """
    lines.extend([
        f"| {heading} | Số luồng (p) | Thời gian (s) | Speedup | Efficiency | Min–max (s) |",
        "|---:|:---|---:|---:|---:|---:|",
    ])
    for label, value in zip(labels, values):
        rows = grouped[grouped.size_label == label].sort_values(
            ["mode", "threads"], ascending=[False, True])
        seq = rows[rows["mode"] == "sequential"].total_time.item()
        expected = [1, 2, 4, 8, 12, 16] if all_threads else [16]
        if not set(expected).issubset(rows[rows["mode"] == "parallel"].threads):
            raise ValueError(f"Thiếu cấu hình OpenMP của {label}")
        for row in rows.itertuples():
            if row.mode == "parallel" and row.threads not in expected:
                continue
            name = "1 (tuần tự)" if row.mode == "sequential" else f"{row.threads} (OpenMP)"
            time = row.total_time
            speed = seq / time if time > 0 and seq > 0 else None
            metrics = f"{speed:.2f}× | {speed / row.threads:.1%}" if speed else "— | —"
            size = f"{value:,}".replace(",", ".")
            lines.append(f"| {size} | {name} | {time:.5f} | {metrics} | "
                         f"{row.min_time:.5f}–{row.max_time:.5f} |")
    lines.append("")


def append_time_breakdown(lines, grouped, labels, values):
    """Đối chiếu các thành phần thời gian ở quy mô lớn nhất."""
    lines.extend([
        f"### Thành phần thời gian với N = {values[-1]:,}".replace(",", "."), "",
        "Mỗi cột là trung vị riêng của 5 lượt đo. Tổng các trung vị có thể khác trung vị tổng thời gian.", "",
        "| Số luồng | I/O (s) | Khởi tạo (s) | Tính toán (s) | Tổng (s) |",
        "|:---|---:|---:|---:|---:|",
    ])
    rows = grouped[grouped.size_label == labels[-1]].sort_values(
        ["mode", "threads"], ascending=[False, True])
    for row in rows.itertuples():
        name = "1 (tuần tự)" if row.mode == "sequential" else f"{row.threads} (OpenMP)"
        lines.append(f"| {name} | {row.io_time:.5f} | {row.init_time:.5f} | "
                     f"{row.compute_time:.5f} | {row.total_time:.5f} |")
    lines.append("")


def append_sweep_results(lines):
    """Thêm khảo sát N, D, K, số luồng và kết quả phân cụm vào báo cáo."""
    raw = pd.read_csv(SWEEP_CSV)
    grouped, _ = compute_speedup_efficiency(raw, ["data_type", "size_label"])
    plot_scenarios(grouped)
    lines.extend([
        "## K-means trên dữ liệu blobs", "",
        "Gán cụm và tính SSE dùng dynamic với chunk tính theo N, D và số luồng. "
        "Cập nhật tâm dùng static. Các khảo sát N, D, K và số luồng dùng khởi tạo ngẫu nhiên với seed 17.", "",
    ])
    for symbol, title, labels, values, fixed in SCENARIOS:
        lines.extend([f"### {title} ({symbol})", "", f"Giữ cố định {fixed}.", ""])
        append_table(lines, grouped, labels, values, title)
    lines.extend(["### Số luồng OpenMP", "", "Giữ cố định D = 5, K = 5.", ""])
    append_table(lines, grouped, KMEANS_N_ORDER, SCENARIOS[0][3], "Số điểm (N)", True)
    append_time_breakdown(lines, grouped, KMEANS_N_ORDER, SCENARIOS[0][3])
    lines.extend(["### Kết quả phân cụm", "",
                  "SSE và số vòng lặp lấy từ bản tuần tự. Dấu ＊ đánh dấu cấu hình chạy đủ 100 vòng. "
                  "Log hiện tại chưa phân biệt đạt ngưỡng ở vòng cuối với dừng do giới hạn.", "",
                  "| Tệp | N | D | K | SSE cuối | Số vòng | Khớp với OpenMP |",
                  "|:---|---:|---:|---:|---:|---:|:---:|"])
    for label, rows in raw.groupby("size_label", sort=False):
        source = Path("data/kmeans/sweep")
        if label != "base":
            source /= label.split("_")[0]
        with (source / f"{label}.csv").open() as f:
            n, d, k = map(int, f.readline().split(","))
        ref = rows[rows["mode"] == "sequential"].iloc[0]
        # Thứ tự cộng trong reduction có thể gây sai khác nhỏ ở phần thập phân.
        match = np.allclose(rows.sse, ref.sse, rtol=1e-7) and rows.iterations.nunique() == 1
        mark = "＊" if ref.iterations == 100 else ""
        lines.append(f"| {label}.csv | {n} | {d} | {k} | {ref.sse:.4f} | "
                     f"{ref.iterations}{mark} | {'Có' if match else 'Không'} |")
    lines.append("")


def append_init_comparison(lines, path, heading):
    """Thêm so sánh các phương pháp khởi tạo và xuất số đo theo từng seed."""
    raw = pd.read_csv(path)
    keys = ["data_type", "size_label", "k", "init_method", "seed"]
    grouped, perf = compute_speedup_efficiency(raw, keys)
    by_config = keys + ["mode", "threads"]
    convergence = raw.groupby(by_config)[["sse", "iterations"]].median().reset_index()
    grouped = grouped.merge(convergence, on=by_config, validate="one_to_one")
    grouped = grouped.merge(perf[keys + ["threads", "speedup_total"]], on=keys + ["threads"],
                            how="left", validate="many_to_one")
    grouped.loc[grouped["mode"] == "sequential", "speedup_total"] = 1.0
    if perf.empty or len(perf) != grouped["mode"].eq("parallel").sum():
        raise ValueError("Thiếu cặp tuần tự và OpenMP có cùng phương pháp và seed.")
    grouped.to_csv(path.with_name("summary_kmeans_init.csv"), index=False)

    lines.extend([
        heading, "",
        "Dữ liệu mốc có 100.000 điểm, 5 chiều và 5 cụm. Mỗi cấu hình có 5 lượt đo sau lượt làm nóng. "
        "Các giá trị dưới đây là trung vị qua các seed của trung vị từng cấu hình.", "",
        "Speedup được tính trên từng cặp tuần tự và OpenMP dùng cùng tệp, phương pháp và seed.", "",
        "| Khởi tạo | Bản chạy | Số seed | Khởi tạo (s) | Tính toán (s) | Tổng (s) | SSE cuối | Số vòng | Speedup |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for (method, mode, threads), rows in grouped.groupby(["init_method", "mode", "threads"], sort=False):
        label = "Tuần tự" if mode == "sequential" else f"OpenMP {threads} luồng"
        metrics = rows[["init_time", "compute_time", "total_time", "sse", "iterations", "speedup_total"]].median()
        lines.append(f"| {method} | {label} | {rows.seed.nunique()} | {metrics.init_time:.6f} | "
                     f"{metrics.compute_time:.6f} | {metrics.total_time:.6f} | {metrics.sse:.4f} | "
                     f"{metrics.iterations:g} | {metrics.speedup_total:.2f}× |")
    lines.append("")


def write_report():
    """Gộp các kết quả thực nghiệm hiện có vào results/tong_ket.md."""
    output_dir = Path(RESULTS_DIR)
    init_path = output_dir / "kmeans_init_results.csv"
    dot_path = output_dir / "dot_results.csv"
    has_sweep = Path(SWEEP_CSV).is_file()
    lines = [
        "# Tổng kết thực nghiệm", "",
        "Mỗi cấu hình chạy 1 lượt làm nóng và 5 lượt đo. Thời gian là trung vị của tổng thời gian "
        "đọc dữ liệu, khởi tạo và tính toán. Min–max ghi hai giá trị nhỏ nhất và lớn nhất.", "",
        "Speedup = T tuần tự / T song song trên cùng tệp. Efficiency = Speedup / p, biểu diễn theo phần trăm. "
        "Dòng tuần tự là mốc 1× và 100%.", "",
    ]
    if has_sweep:
        append_sweep_results(lines)
    if init_path.is_file():
        heading = "### So sánh cách khởi tạo" if has_sweep else "## So sánh cách khởi tạo K-means"
        append_init_comparison(lines, init_path, heading)
    if dot_path.is_file():
        dot = pd.read_csv(dot_path)
        dot_grouped, _ = compute_speedup_efficiency(dot, ["size_label"])
        lengths = [int(dot[dot.size_label == label].n.iloc[0]) for label in SIZE_ORDER]
        lines.extend(["## Tích vô hướng", ""])
        append_table(lines, dot_grouped, SIZE_ORDER, lengths, "Độ dài vector (N)", True)
        append_time_breakdown(lines, dot_grouped, SIZE_ORDER, lengths)
    if has_sweep or init_path.is_file() or dot_path.is_file():
        report = output_dir / "tong_ket.md"
        report.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    print("=== BẮT ĐẦU VẼ BIỂU ĐỒ BÁO CÁO ===")
    kmeans_csv = SWEEP_CSV if os.path.isfile(SWEEP_CSV) else os.path.join(RESULTS_DIR, "kmeans_results.csv")
    plot_kmeans_performance(kmeans_csv)
    plot_kmeans_clusters()
    plot_dot_product_performance(os.path.join(RESULTS_DIR, "dot_results.csv"))
    write_report()
    print("=== ĐÃ XUẤT BIỂU ĐỒ VÀ BẢNG TỔNG HỢP VÀO plots/ VÀ results/ ===")
