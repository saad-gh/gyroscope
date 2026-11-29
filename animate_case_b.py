import argparse
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.widgets import Slider


def rot_x(theta: float) -> np.ndarray:
    c, s = np.cos(theta), np.sin(theta)
    return np.array([
        [1.0, 0.0, 0.0],
        [0.0,   c,  -s],
        [0.0,   s,   c],
    ])


def rot_y(theta: float) -> np.ndarray:
    c, s = np.cos(theta), np.sin(theta)
    return np.array([
        [  c, 0.0,   s],
        [0.0, 1.0, 0.0],
        [ -s, 0.0,   c],
    ])


def case_b_rotation_matrix(t: float, omega: float = 1.0, alpha: float = np.pi / 4) -> np.ndarray:
    """
    Case B rotation matrix for the unprimed frame:
        R(t) = R_y(-alpha) @ R_x(omega * t) @ R_y((omega / 4) * t + alpha)
    """
    return rot_y(-alpha) @ rot_x(omega * t) @ rot_y(0.25 * omega * t + alpha)


def case_b_trace_explicit(t: np.ndarray, R: float = 1.0, omega: float = 1.0, alpha: float = np.pi / 4) -> np.ndarray:
    """
    Closed-form trajectory of P(t) = -R * cos(alpha) * x_hat(t) + R * sin(alpha) * z_hat(t) for Case B:
      General alpha:
        u2 = (omega / 4) * t + 2 * alpha
        X(t) = R * [ -cos(alpha) * cos(u2) - sin(alpha) * cos(omega*t) * sin(u2) ]
        Y(t) = -R * sin(omega*t) * sin(u2)
        Z(t) = R * [ -sin(alpha) * cos(u2) + cos(alpha) * cos(omega*t) * sin(u2) ]
      For alpha = pi/4 (2*alpha = pi/2):
        X(t) = (sqrt(2)/2) R [ sin(omega*t/4) - cos(omega*t/4) cos(omega*t) ]
        Y(t) = -R sin(omega*t) cos(omega*t/4)
        Z(t) = (sqrt(2)/2) R [ sin(omega*t/4) + cos(omega*t/4) cos(omega*t) ]
    """
    u2 = 0.25 * omega * t + 2.0 * alpha
    X = R * (-np.cos(alpha) * np.cos(u2) - np.sin(alpha) * np.cos(omega * t) * np.sin(u2))
    Y = -R * np.sin(omega * t) * np.sin(u2)
    Z = R * (-np.sin(alpha) * np.cos(u2) + np.cos(alpha) * np.cos(omega * t) * np.sin(u2))
    return np.vstack([X, Y, Z])


def case_b_perp_normal_explicit(t: np.ndarray, R: float = 1.0, omega: float = 1.0, alpha: float = np.pi / 4) -> np.ndarray:
    """
    Trajectory of the vector Q(t) = R * y_hat(t) perpendicular to the center of the Perp Circle (xz-plane):
        X_Q(t) = -R * sin(alpha) * sin(omega * t)
        Y_Q(t) =  R * cos(omega * t)
        Z_Q(t) =  R * cos(alpha) * sin(omega * t)
    """
    X = -R * np.sin(alpha) * np.sin(omega * t)
    Y = R * np.cos(omega * t)
    Z = R * np.cos(alpha) * np.sin(omega * t)
    return np.vstack([X, Y, Z])


def generate_overview_figure(R: float = 1.0, omega: float = 1.0, alpha: float = np.pi / 4, out_path: str = "case_b_overview.png"):
    T = 8.0 * np.pi / omega
    t_dense = np.linspace(0.0, T, 2000)
    P = case_b_trace_explicit(t_dense, R=R, omega=omega, alpha=alpha)
    neg_P = -P
    Q = case_b_perp_normal_explicit(t_dense, R=R, omega=omega, alpha=alpha)
    alpha_deg = np.degrees(alpha)

    fig = plt.figure(figsize=(14, 10), dpi=140)
    fig.suptitle(f"Case B: Spherical Traces of $\\pm P(t)$ and Perp Circle Normal $\\pm R\\hat{{y}}(t)$\n"
                 f"$R(t) = R_y(-\\alpha)\\,R_x(\\omega t)\\,R_y(\\frac{{\\omega}}{{4}}t + \\alpha),\\ \\alpha = {alpha_deg:.1f}^\\circ$",
                 fontsize=13, fontweight="bold")

    # 1. 3D Sphere + Full Traces (+P, -P, and Perp Circle Normal Q)
    ax3d = fig.add_subplot(2, 2, 1, projection="3d")
    u_sph = np.linspace(0, 2 * np.pi, 48)
    v_sph = np.linspace(0, np.pi, 24)
    xs = R * np.outer(np.cos(u_sph), np.sin(v_sph))
    ys = R * np.outer(np.sin(u_sph), np.sin(v_sph))
    zs = R * np.outer(np.ones_like(u_sph), np.cos(v_sph))
    ax3d.plot_surface(xs, ys, zs, color="lightsteelblue", alpha=0.15, edgecolor="none")
    ax3d.plot_wireframe(xs, ys, zs, color="slategray", alpha=0.15, linewidth=0.4, rstride=2, cstride=4)

    ax3d.plot(P[0], P[1], P[2], color="#d9480f", linewidth=2.0, label="Trace $+P(t)$")
    ax3d.plot(neg_P[0], neg_P[1], neg_P[2], color="#0c8599", linewidth=2.0, linestyle="--", label="Trace $-P(t)$")
    ax3d.plot(Q[0], Q[1], Q[2], color="#f59f00", linewidth=2.0, label="Perp Circle Normal Trail $\\pm R\\hat{y}(t)$")
    ax3d.scatter([P[0, 0]], [P[1, 0]], [P[2, 0]], color="#e03131", s=45, zorder=5, label="$+P(0)$")
    ax3d.scatter([neg_P[0, 0]], [neg_P[1, 0]], [neg_P[2, 0]], color="#1098ad", s=45, zorder=5, label="$-P(0)$")

    ax3d.set_xlim([-1.2 * R, 1.2 * R])
    ax3d.set_ylim([-1.2 * R, 1.2 * R])
    ax3d.set_zlim([-1.2 * R, 1.2 * R])
    ax3d.set_box_aspect((1, 1, 1))
    ax3d.set_xlabel("X")
    ax3d.set_ylabel("Y")
    ax3d.set_zlabel("Z")
    ax3d.set_title("3D Traces of $+P(t)$ and $-P(t)$")
    ax3d.legend(loc="upper left", fontsize=8)
    ax3d.view_init(elev=24, azim=38)

    # 2. XY Projection
    ax_xy = fig.add_subplot(2, 2, 2)
    theta_c = np.linspace(0, 2 * np.pi, 300)
    ax_xy.plot(R * np.cos(theta_c), R * np.sin(theta_c), "--", color="gray", alpha=0.5, label="Equator $r=R$")
    ax_xy.plot(P[0], P[1], color="#d9480f", linewidth=1.6, label="$+P(t)$")
    ax_xy.plot(neg_P[0], neg_P[1], color="#0c8599", linewidth=1.4, linestyle="--", label="$-P(t)$")
    ax_xy.scatter([P[0, 0]], [P[1, 0]], color="#e03131", s=40, zorder=5)
    ax_xy.scatter([neg_P[0, 0]], [neg_P[1, 0]], color="#1098ad", s=40, zorder=5)
    ax_xy.set_aspect("equal")
    ax_xy.set_xlabel("X")
    ax_xy.set_ylabel("Y")
    ax_xy.set_title("Top View (XY Projection)")
    ax_xy.grid(True, alpha=0.3)
    ax_xy.legend(fontsize=8)

    # 3. XZ Projection
    ax_xz = fig.add_subplot(2, 2, 3)
    ax_xz.plot(R * np.cos(theta_c), R * np.sin(theta_c), "--", color="gray", alpha=0.5)
    ax_xz.plot(P[0], P[2], color="#d9480f", linewidth=1.6, label="$+P(t)$")
    ax_xz.plot(neg_P[0], neg_P[2], color="#0c8599", linewidth=1.4, linestyle="--", label="$-P(t)$")
    ax_xz.scatter([P[0, 0]], [P[2, 0]], color="#e03131", s=40, zorder=5)
    ax_xz.scatter([neg_P[0, 0]], [neg_P[2, 0]], color="#1098ad", s=40, zorder=5)
    ax_xz.set_aspect("equal")
    ax_xz.set_xlabel("X")
    ax_xz.set_ylabel("Z")
    ax_xz.set_title("Side View (XZ Projection)")
    ax_xz.grid(True, alpha=0.3)
    ax_xz.legend(fontsize=8)

    # 4. Coordinates vs Time
    ax_t = fig.add_subplot(2, 2, 4)
    norm_t = t_dense / T
    ax_t.plot(norm_t, P[0] / R, label="$+X(t)/R$", color="#e03131")
    ax_t.plot(norm_t, P[1] / R, label="$+Y(t)/R$", color="#1971c2")
    ax_t.plot(norm_t, P[2] / R, label="$+Z(t)/R$", color="#2f9e44")
    ax_t.plot(norm_t, neg_P[0] / R, label="$-X(t)/R$", color="#e03131", linestyle="--", alpha=0.55)
    ax_t.plot(norm_t, neg_P[1] / R, label="$-Y(t)/R$", color="#1971c2", linestyle="--", alpha=0.55)
    ax_t.plot(norm_t, neg_P[2] / R, label="$-Z(t)/R$", color="#2f9e44", linestyle="--", alpha=0.55)
    ax_t.set_xlabel("Normalized Time $t / T$  ($T = 8\\pi / \\omega$)")
    ax_t.set_ylabel("Coordinate / R")
    ax_t.set_title("Coordinates of $\\pm P(t)$ Over One Full Period")
    ax_t.grid(True, alpha=0.3)
    ax_t.legend(fontsize=7.5, ncol=2)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_path)
    plt.close(fig)


def create_animation(
    R: float = 1.0,
    omega: float = 1.0,
    alpha: float = np.pi / 4,
    n_frames: int = 180,
    fps: int = 25,
    gif_path: str = "case_b_trace.gif",
    show_interactive: bool = False,
):
    T = 8.0 * np.pi / omega
    t_frames = np.linspace(0.0, T, n_frames, endpoint=False)
    t_dense = np.linspace(0.0, T, 1600)
    state = {"alpha": float(alpha)}

    P_full = case_b_trace_explicit(t_dense, R=R, omega=omega, alpha=state["alpha"])
    neg_P_full = -P_full

    phi = np.linspace(0.0, 2.0 * np.pi, 200)

    fig = plt.figure(figsize=(10, 8.5), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    if show_interactive:
        fig.subplots_adjust(bottom=0.12)

    # Translucent reference sphere
    u_sph = np.linspace(0, 2 * np.pi, 40)
    v_sph = np.linspace(0, np.pi, 20)
    xs = R * np.outer(np.cos(u_sph), np.sin(v_sph))
    ys = R * np.outer(np.sin(u_sph), np.sin(v_sph))
    zs = R * np.outer(np.ones_like(u_sph), np.cos(v_sph))
    ax.plot_surface(xs, ys, zs, color="lightsteelblue", alpha=0.12, edgecolor="none")
    ax.plot_wireframe(xs, ys, zs, color="slategray", alpha=0.14, linewidth=0.4, rstride=2, cstride=4)

    # Inertial axes (faint reference)
    axis_len = 1.15 * R
    ax.plot([-axis_len, axis_len], [0, 0], [0, 0], color="gray", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.plot([0, 0], [-axis_len, axis_len], [0, 0], color="gray", linestyle=":", linewidth=0.8, alpha=0.5)
    ax.plot([0, 0], [0, 0], [-axis_len, axis_len], color="gray", linestyle=":", linewidth=0.8, alpha=0.5)

    # Faint full trajectory guides for +P(t) and -P(t)
    full_pos_guide, = ax.plot(P_full[0], P_full[1], P_full[2], color="#ffa94d", alpha=0.26, linewidth=1.0, linestyle="--", label="Full Path $+P(t)$")
    full_neg_guide, = ax.plot(neg_P_full[0], neg_P_full[1], neg_P_full[2], color="#3bc9db", alpha=0.26, linewidth=1.0, linestyle="--", label="Full Path $-P(t)$")

    # Dynamic plot elements
    unprimed_circle_line, = ax.plot([], [], [], color="#1c7ed6", linewidth=2.2, label="Unprimed Circle ($yz$ plane)")
    primed_circle_line, = ax.plot([], [], [], color="#2b8a3e", linewidth=2.0, linestyle="-.", label="Primed Circle ($y'z'$ plane)")
    perp_circle_line, = ax.plot([], [], [], color="#e64980", linewidth=2.0, label="Perp Circle ($xz$ plane through $\\pm P$)")
    z0_circle_line, = ax.plot([], [], [], color="#862e9c", linewidth=1.1, linestyle=":", alpha=0.7, label="$z=0$ Dynamic Plane ($xy$)")

    intersect_line, = ax.plot([], [], [], color="#f59f00", linewidth=2.4, label="Perp Circle Normal $\\pm R\\hat{y}(t)$")
    intersect_pts, = ax.plot([], [], [], "o", color="#f59f00", markersize=6)
    perp_normal_trail_line, = ax.plot([], [], [], color="#f59f00", linewidth=2.0, alpha=0.85, label="Swept Trail of $+R\\hat{y}(t)$")
    neg_perp_normal_trail_line, = ax.plot([], [], [], color="#f59f00", linewidth=1.6, linestyle="--", alpha=0.65, label="Swept Trail of $-R\\hat{y}(t)$")
    perp_normal_spokes_line, = ax.plot([], [], [], color="#fcc419", linewidth=0.9, alpha=0.32)

    normal_unprimed_line, = ax.plot([], [], [], color="#1c7ed6", linewidth=1.6, alpha=0.85, label="Unprimed Normal $\\hat{x}(t)$")
    normal_primed_line, = ax.plot([], [], [], color="#2b8a3e", linewidth=1.6, alpha=0.85, label="Primed Normal $\\hat{x}'(t)$")

    trace_line, = ax.plot([], [], [], color="#d9480f", linewidth=2.6, label="Trace of $+P(t)$")
    neg_trace_line, = ax.plot([], [], [], color="#0c8599", linewidth=2.6, label="Trace of $-P(t)$")

    pole_pt, = ax.plot([], [], [], "o", color="#e03131", markersize=8, label="$+P(t)$")
    neg_pole_pt, = ax.plot([], [], [], "o", color="#1098ad", markersize=8, label="$-P(t)$")
    pole_vec, = ax.plot([], [], [], color="#e03131", linewidth=1.8)
    neg_pole_vec, = ax.plot([], [], [], color="#1098ad", linewidth=1.8)

    title_text = ax.set_title("", fontsize=11, fontweight="bold", pad=12)

    ax.set_xlim([-1.2 * R, 1.2 * R])
    ax.set_ylim([-1.2 * R, 1.2 * R])
    ax.set_zlim([-1.2 * R, 1.2 * R])
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.view_init(elev=24, azim=38)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.14, 1.02), fontsize=8.0, framealpha=0.9)

    if show_interactive:
        ax_slider = fig.add_axes([0.20, 0.04, 0.60, 0.03])
        alpha_slider = Slider(ax_slider, "Angle α (deg)", 0.0, 90.0, valinit=np.degrees(state["alpha"]), valstep=0.5)

        def on_alpha_change(val):
            state["alpha"] = np.radians(val)
            pf = case_b_trace_explicit(t_dense, R=R, omega=omega, alpha=state["alpha"])
            npf = -pf
            full_pos_guide.set_data(pf[0], pf[1])
            full_pos_guide.set_3d_properties(pf[2])
            full_neg_guide.set_data(npf[0], npf[1])
            full_neg_guide.set_3d_properties(npf[2])

        alpha_slider.on_changed(on_alpha_change)

    def update(frame_idx: int):
        t = t_frames[frame_idx]
        cur_alpha = state["alpha"]
        R_mat = case_b_rotation_matrix(t, omega=omega, alpha=cur_alpha)

        # Unprimed orthonormal basis vectors
        x_hat = R_mat[:, 0]
        y_hat = R_mat[:, 1]
        z_hat = R_mat[:, 2]

        # Primed orthonormal basis vectors (coupled at angle alpha about shared intersection line y_hat)
        R_prime = R_mat @ rot_y(-cur_alpha)
        xp_hat = R_prime[:, 0]
        yp_hat = R_prime[:, 1]  # Identical to y_hat
        zp_hat = R_prime[:, 2]

        # 1. Unprimed circle in span(y_hat, z_hat)
        c_unprimed = R * (np.outer(y_hat, np.cos(phi)) + np.outer(z_hat, np.sin(phi)))
        unprimed_circle_line.set_data(c_unprimed[0], c_unprimed[1])
        unprimed_circle_line.set_3d_properties(c_unprimed[2])

        # 2. Primed circle in span(yp_hat, zp_hat)
        c_primed = R * (np.outer(yp_hat, np.cos(phi)) + np.outer(zp_hat, np.sin(phi)))
        primed_circle_line.set_data(c_primed[0], c_primed[1])
        primed_circle_line.set_3d_properties(c_primed[2])

        # 2b. Perpendicular circle in span(x_hat, z_hat) passing through +P(t) and -P(t)
        c_perp = R * (np.outer(x_hat, np.cos(phi)) + np.outer(z_hat, np.sin(phi)))
        perp_circle_line.set_data(c_perp[0], c_perp[1])
        perp_circle_line.set_3d_properties(c_perp[2])

        # 3. z=0 dynamic plane great circle in span(x_hat, y_hat)
        c_z0 = R * (np.outer(x_hat, np.cos(phi)) + np.outer(y_hat, np.sin(phi)))
        z0_circle_line.set_data(c_z0[0], c_z0[1])
        z0_circle_line.set_3d_properties(c_z0[2])

        # 4. Line of intersection across +-R * y_hat
        inter_seg = np.column_stack([-R * y_hat, R * y_hat])
        intersect_line.set_data(inter_seg[0], inter_seg[1])
        intersect_line.set_3d_properties(inter_seg[2])
        intersect_pts.set_data(inter_seg[0], inter_seg[1])
        intersect_pts.set_3d_properties(inter_seg[2])

        # 5. Normals x_hat and xp_hat
        n_u = np.column_stack([np.zeros(3), 0.85 * R * x_hat])
        normal_unprimed_line.set_data(n_u[0], n_u[1])
        normal_unprimed_line.set_3d_properties(n_u[2])

        n_p = np.column_stack([np.zeros(3), 0.85 * R * xp_hat])
        normal_primed_line.set_data(n_p[0], n_p[1])
        normal_primed_line.set_3d_properties(n_p[2])

        # 6. Points +P(t) and -P(t) and traces up to current time t
        P_now = R * (-np.cos(cur_alpha) * x_hat + np.sin(cur_alpha) * z_hat)
        neg_P_now = -P_now

        pole_pt.set_data([P_now[0]], [P_now[1]])
        pole_pt.set_3d_properties([P_now[2]])
        neg_pole_pt.set_data([neg_P_now[0]], [neg_P_now[1]])
        neg_pole_pt.set_3d_properties([neg_P_now[2]])

        p_seg = np.column_stack([np.zeros(3), P_now])
        pole_vec.set_data(p_seg[0], p_seg[1])
        pole_vec.set_3d_properties(p_seg[2])

        np_seg = np.column_stack([np.zeros(3), neg_P_now])
        neg_pole_vec.set_data(np_seg[0], np_seg[1])
        neg_pole_vec.set_3d_properties(np_seg[2])

        t_hist = np.linspace(0.0, max(t, 1e-6), max(2, frame_idx * 8))
        P_hist = case_b_trace_explicit(t_hist, R=R, omega=omega, alpha=cur_alpha)
        neg_P_hist = -P_hist

        trace_line.set_data(P_hist[0], P_hist[1])
        trace_line.set_3d_properties(P_hist[2])
        neg_trace_line.set_data(neg_P_hist[0], neg_P_hist[1])
        neg_trace_line.set_3d_properties(neg_P_hist[2])

        # 7. Swept trail of the Perp Circle normal +-R * y_hat(t)
        Q_hist = case_b_perp_normal_explicit(t_hist, R=R, omega=omega, alpha=cur_alpha)
        neg_Q_hist = -Q_hist
        perp_normal_trail_line.set_data(Q_hist[0], Q_hist[1])
        perp_normal_trail_line.set_3d_properties(Q_hist[2])
        neg_perp_normal_trail_line.set_data(neg_Q_hist[0], neg_Q_hist[1])
        neg_perp_normal_trail_line.set_3d_properties(neg_Q_hist[2])

        t_spokes = np.linspace(0.0, max(t, 1e-6), max(2, frame_idx // 3 + 2))
        Q_spokes = case_b_perp_normal_explicit(t_spokes, R=R, omega=omega, alpha=cur_alpha)
        sx, sy, sz = [], [], []
        for k in range(Q_spokes.shape[1]):
            sx.extend([-Q_spokes[0, k], Q_spokes[0, k], np.nan])
            sy.extend([-Q_spokes[1, k], Q_spokes[1, k], np.nan])
            sz.extend([-Q_spokes[2, k], Q_spokes[2, k], np.nan])
        perp_normal_spokes_line.set_data(np.asarray(sx), np.asarray(sy))
        perp_normal_spokes_line.set_3d_properties(np.asarray(sz))

        angle_deg = np.degrees(np.arccos(np.clip(np.dot(x_hat, xp_hat), -1.0, 1.0)))
        title_text.set_text(
            f"Case B Spherical Traces of ±P(t) & ±Rŷ(t)  |  t/T = {t/T:.2f}  |  "
            f"Inter-plane Angle α = {angle_deg:.1f}°"
        )
        return (
            unprimed_circle_line,
            primed_circle_line,
            perp_circle_line,
            z0_circle_line,
            intersect_line,
            intersect_pts,
            perp_normal_trail_line,
            neg_perp_normal_trail_line,
            perp_normal_spokes_line,
            normal_unprimed_line,
            normal_primed_line,
            trace_line,
            neg_trace_line,
            pole_pt,
            neg_pole_pt,
            pole_vec,
            neg_pole_vec,
            title_text,
        )

    anim = FuncAnimation(fig, update, frames=n_frames, interval=1000 // fps, blit=False)

    if gif_path:
        writer = PillowWriter(fps=fps)
        anim.save(gif_path, writer=writer)

    if show_interactive:
        plt.show()
    else:
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Animate Case B Gyroscopic Spherical Trace")
    parser.add_argument("--R", type=float, default=1.0, help="Sphere/circle radius R")
    parser.add_argument("--omega", type=float, default=1.0, help="Unprimed angular rate omega")
    parser.add_argument("--alpha", type=float, default=45.0, help="Inter-plane angle alpha in degrees [0, 90]")
    parser.add_argument("--frames", type=int, default=160, help="Number of animation frames")
    parser.add_argument("--fps", type=int, default=25, help="Frames per second")
    parser.add_argument("--gif", type=str, default="case_b_trace.gif", help="Output GIF filename")
    parser.add_argument("--overview", type=str, default="case_b_overview.png", help="Output overview PNG filename")
    parser.add_argument("--show", action="store_true", help="Open interactive 3D Matplotlib window with alpha slider")
    args = parser.parse_args()

    if not (0.0 <= args.alpha <= 90.0):
        raise ValueError(f"--alpha must be between 0 and 90 degrees (got {args.alpha})")

    if not args.show:
        matplotlib.use("Agg")

    alpha_rad = np.radians(args.alpha)

    # Verify numerical consistency between matrix product R(t)p_0 and explicit equations across alpha in [0, 90]
    for a_deg in [0.0, 22.5, args.alpha, 45.0, 67.5, 90.0]:
        a_rad = np.radians(a_deg)
        p0_body = np.array([-np.cos(a_rad), 0.0, np.sin(a_rad)])
        t_test = np.linspace(0, 8 * np.pi / args.omega, 25)
        for ti in t_test:
            p_mat = args.R * (case_b_rotation_matrix(ti, omega=args.omega, alpha=a_rad) @ p0_body)
            p_exp = case_b_trace_explicit(ti, R=args.R, omega=args.omega, alpha=a_rad).ravel()
            assert np.allclose(p_mat, p_exp, atol=1e-12), f"Mismatch at alpha={a_deg}, t={ti}: {p_mat} vs {p_exp}"

    generate_overview_figure(R=args.R, omega=args.omega, alpha=alpha_rad, out_path=args.overview)
    create_animation(
        R=args.R,
        omega=args.omega,
        alpha=alpha_rad,
        n_frames=args.frames,
        fps=args.fps,
        gif_path=args.gif,
        show_interactive=args.show,
    )
    print(f"Saved overview plot to: {args.overview}")
    print(f"Saved 3D animation to:  {args.gif}")
