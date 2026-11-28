# Starter code for the Coursera SDC Course 2 final project.
#
# Author: Trevor Ablett and Jonathan Kelly
# University of Toronto Institute for Aerospace Studies
import pickle
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from rotations import angle_normalize, rpy_jacobian_axis_angle, skew_symmetric, Quaternion

#### 1. Data ###################################################################################

################################################################################################
# This is where you will load the data from the pickle files. For parts 1 and 2, you will use
# p1_data.pkl. For Part 3, you will use pt3_data.pkl.
################################################################################################
with open('data/pt1_data.pkl', 'rb') as file:
#with open('data/pt3_data.pkl', 'rb') as file:
    data = pickle.load(file)

################################################################################################
# Each element of the data dictionary is stored as an item from the data dictionary, which we
# will store in local variables, described by the following:
#   gt: Data object containing ground truth. with the following fields:
#     a: Acceleration of the vehicle, in the inertial frame
#     v: Velocity of the vehicle, in the inertial frame
#     p: Position of the vehicle, in the inertial frame
#     alpha: Rotational acceleration of the vehicle, in the inertial frame
#     w: Rotational velocity of the vehicle, in the inertial frame
#     r: Rotational position of the vehicle, in Euler (XYZ) angles in the inertial frame
#     _t: Timestamp in ms.
#   imu_f: StampedData object with the imu specific force data (given in vehicle frame).
#     data: The actual data
#     t: Timestamps in ms.
#   imu_w: StampedData object with the imu rotational velocity (given in the vehicle frame).
#     data: The actual data
#     t: Timestamps in ms.
#   gnss: StampedData object with the GNSS data.
#     data: The actual data
#     t: Timestamps in ms.
#   lidar: StampedData object with the LIDAR data (positions only).
#     data: The actual data
#     t: Timestamps in ms.
################################################################################################
gt = data['gt']
imu_f = data['imu_f']
imu_w = data['imu_w']
gnss = data['gnss']
lidar = data['lidar']

################################################################################################
# Let's plot the ground truth trajectory to see what it looks like. When you're testing your
# code later, feel free to comment this out.
################################################################################################
gt_fig = plt.figure()
ax = gt_fig.add_subplot(111, projection='3d')
ax.plot(gt.p[:,0], gt.p[:,1], gt.p[:,2])
ax.set_xlabel('x [m]')
ax.set_ylabel('y [m]')
ax.set_zlabel('z [m]')
ax.set_title('Ground Truth trajectory')
ax.set_zlim(-1, 5)
plt.show()

################################################################################################
# Remember that our LIDAR data is actually just a set of positions estimated from a separate
# scan-matching system, so we can insert it into our solver as another position measurement,
# just as we do for GNSS. However, the LIDAR frame is not the same as the frame shared by the
# IMU and the GNSS. To remedy this, we transform the LIDAR data to the IMU frame using our 
# known extrinsic calibration rotation matrix C_li and translation vector t_i_li.
#
# THIS IS THE CODE YOU WILL MODIFY FOR PART 2 OF THE ASSIGNMENT.
################################################################################################
# Correct calibration rotation matrix, corresponding to Euler RPY angles (0.05, 0.05, 0.1).
C_li = np.array([
   [ 0.99376, -0.09722,  0.05466],
   [ 0.09971,  0.99401, -0.04475],
   [-0.04998,  0.04992,  0.9975 ]
])

# Incorrect calibration rotation matrix, corresponding to Euler RPY angles (0.05, 0.05, 0.05).
'''
C_li = np.array([
     [ 0.9975 , -0.04742,  0.05235],
     [ 0.04992,  0.99763, -0.04742],
     [-0.04998,  0.04992,  0.9975 ]
])
'''

t_i_li = np.array([0.5, 0.1, 0.5])

# Transform from the LIDAR frame to the vehicle (IMU) frame.
lidar.data = (C_li @ lidar.data.T).T + t_i_li

#### 2. Constants ##############################################################################

################################################################################################
# Now that our data is set up, we can start getting things ready for our solver. One of the
# most important aspects of a filter is setting the estimated sensor variances correctly.
# We set the values here.
################################################################################################
var_imu_f = 0.10
var_imu_w = 0.25
var_gnss  = 0.01
var_lidar = 1 #100 #1.00
R_gnss = var_gnss*np.eye(3)
#R_lidar = var_lidar*np.eye(3)
R_lidar = np.diag([100, 100, 10])

################################################################################################
# We can also set up some constants that won't change for any iteration of our solver.
################################################################################################
g = np.array([0, 0, -9.81])  # gravity
l_jac = np.zeros([9, 6])
l_jac[3:, :] = np.eye(6)  # motion model noise jacobian
h_jac = np.zeros([3, 9])
h_jac[:, :3] = np.eye(3)  # measurement model jacobian

#### 3. Initial Values #########################################################################

################################################################################################
# Let's set up some initial values for our ES-EKF solver.
################################################################################################
p_est = np.zeros([imu_f.data.shape[0], 3])  # position estimates
v_est = np.zeros([imu_f.data.shape[0], 3])  # velocity estimates
q_est = np.zeros([imu_f.data.shape[0], 4])  # orientation estimates as quaternions
p_cov = np.zeros([imu_f.data.shape[0], 9, 9])  # covariance matrices at each timestep

# Set initial values.
p_est[0] = gt.p[0]
v_est[0] = gt.v[0]
q_est[0] = Quaternion(euler=gt.r[0]).to_numpy()
p_cov[0] = np.zeros(9)  # covariance of estimate
gnss_i  = 0
lidar_i = 0

#### 4. Measurement Update #####################################################################

################################################################################################
# Since we'll need a measurement update for both the GNSS and the LIDAR data, let's make
# a function for it.
################################################################################################
#def measurement_update(sensor_var, p_cov_check, y_k, p_check, v_check, q_check):

    # Measurement noise covariance
    #R = sensor_var * np.eye(3)

def measurement_update(R, p_cov_check, y_k, p_check, v_check, q_check):

    # 3.1 Compute Kalman Gain
    K_k = p_cov_check @ h_jac.T @np.linalg.inv(h_jac @ p_cov_check @ h_jac.T + R)  # Pk HkT inv(Hk Pk HkT + R) # R_GNSS or R_LIDAR

    # 3.2 Compute error state
    del_x_k = K_k @ (y_k - p_check)  # del_x_k = K_k @ (y_k - p_check) # innovation

    # 3.3 Correct predicted state
    p_hat, v_hat = p_check + del_x_k[:3], v_check + del_x_k[3:6] # p_k_hat = p_check + del_p_k, v_k_hat = v_check + del_v_k
    # del_phi = del_x_k[6:]
    q_hat = Quaternion(axis_angle=angle_normalize(del_x_k[6:])).quat_mult_left(q_check, out='np') # q_k_hat = q(del_phi) (x) q_check
    #q_hat = q_hat / np.linalg.norm(q_hat)

    # 3.4 Compute corrected covariance
    p_cov_hat = (np.eye(9) - K_k @ h_jac) @ p_cov_check

    return p_hat, v_hat, q_hat, p_cov_hat


#### 5. Main Filter Loop #######################################################################

################################################################################################
# Now that everything is set up, we can start taking in the sensor data and creating estimates
# for our state in a loop.
################################################################################################

def run_ekf(R_lidar):
    global gnss_i, lidar_i
    #lidar_residuals = []
    #gnss_residuals = []

    for k in range(1, imu_f.data.shape[0]):  # start at 1 b/c we have initial prediction from gt
        delta_t = imu_f.t[k] - imu_f.t[k - 1]
        
        # 1. Update state with IMU inputs
        # Previous state (use copies to avoid modifying previous estimates)
        p_check = p_est[k-1].copy()
        v_check = v_est[k-1].copy()
        q_check = Quaternion(*q_est[k-1]) #.to_numpy()
        p_cov_check = p_cov[k-1]

        # IMU measurements
        f = imu_f.data[k-1]
        w = imu_w.data[k-1]

        # Rotation: IMU frame -> navigation frame
        C_n = q_check.to_mat()

        acceleration = C_n @ f + g
        p_check += delta_t*v_check + delta_t**2 /2 * acceleration
        v_check += delta_t * acceleration
        q_check = Quaternion(axis_angle=angle_normalize(delta_t*w)).quat_mult_left(q_check, out='np')
        
        # 1.1 Linearize the motion model and compute Jacobians
        # motion model jacobian
        F_jac = np.identity(9)
        F_jac[:3,3:6] = delta_t*np.identity(3)
        F_jac[:3,6:] = -delta_t**2/2*skew_symmetric(C_n@f)
        F_jac[3:6,6:] = -delta_t*skew_symmetric(C_n @ f)

        # noise jacobian
        l_jac[0:3, 0:3] = delta_t**2/2 * C_n
        l_jac[3:6, 0:3] = delta_t*C_n
        l_jac[6:9, 3:6] = delta_t*np.eye(3)
        
        Q_k = np.diag([
            var_imu_f, var_imu_f, var_imu_f,
            var_imu_w, var_imu_w, var_imu_w
        ])

        # 2. Propagate uncertainty
        p_cov_check = F_jac @ p_cov_check @ F_jac.T + l_jac @ Q_k @ l_jac.T

        # 3. Check availability of GNSS and LIDAR measurements

        # Update states (save)
        # GNSS measurement update
        if gnss_i < gnss.data.shape[0] and imu_f.t[k] >= gnss.t[gnss_i]:
            y_k = gnss.data[gnss_i]
            #residual = y_k - p_check
            #gnss_residuals.append(residual.copy())
            p_check, v_check, q_check, p_cov_check = measurement_update(R_gnss, p_cov_check, y_k, p_check, v_check, q_check)
            gnss_i += 1
        if lidar_i < lidar.data.shape[0] and imu_f.t[k] >= lidar.t[lidar_i]:
            y_k = lidar.data[lidar_i]
            #residual = y_k - p_check
            #lidar_residuals.append(residual.copy())
            p_check, v_check, q_check, p_cov_check = measurement_update(R_lidar, p_cov_check, y_k, p_check, v_check, q_check)
            lidar_i += 1
        p_est[k], v_est[k], q_est[k], p_cov[k] = p_check, v_check, q_check, p_cov_check

    return p_est, v_est, q_est, p_cov

#p_est, v_est, q_est, p_cov = run_ekf(R_lidar)

'''
#from scipy.optimize import differential_evolution
from itertools import product

def tune_lidar_variances(
    run_ekf,
    gt_positions,
    bounds=((0.1, 100.0), (0.1, 100.0), (0.1, 100.0)),
    stride=1.0
):
    """
    Grid-search three independent LiDAR measurement variances.

    stride: spacing between candidate variance values.
    All EKF samples are used to calculate the objective.
    """

    gt_positions = np.asarray(gt_positions, dtype=float)

    # Generate candidate variance values for each axis.
    variance_ranges = []

    for low, high in bounds:
        values = np.arange(low, high + stride, stride)
        values = values[values <= high]

        # Always include the upper boundary.
        if len(values) == 0 or values[-1] != high:
            values = np.append(values, high)

        variance_ranges.append(values)

    best_error = np.inf
    best_variances = None
    best_positions = None

    total_combinations = np.prod(
        [len(values) for values in variance_ranges]
    )

    count = 0

    for vx, vy, vz in product(*variance_ranges):

        count += 1

        R_lidar = np.diag([vx, vy, vz])

        # Run the complete EKF using all measurements.
        estimated = np.asarray(run_ekf(R_lidar)[0], dtype=float)

        N = min(len(estimated), len(gt_positions))

        # Use ALL available corresponding samples.
        distances = np.linalg.norm(
            estimated[:N] - gt_positions[:N],
            axis=1
        )

        mean_error = np.mean(distances)

        print(
            f"{count}/{total_combinations} | "
            f"Variances: ({vx:.2f}, {vy:.2f}, {vz:.2f}) | "
            f"Mean error: {mean_error:.6f}"
        )

        if mean_error < best_error:
            best_error = mean_error
            best_variances = np.array([vx, vy, vz])
            best_positions = estimated.copy()

    return best_variances, best_error, best_positions

best_variances, best_error, optimized_positions = (
    tune_lidar_variances(
        run_ekf,
        gt.p,
        bounds=(
            (0.1, 10),   # X variance
            (0.1, 10),   # Y variance
            (0.1, 10)    # Z variance
        ),
        stride=10
    )
)

print("Optimized LiDAR variances:")
print("X:", best_variances[0])
print("Y:", best_variances[1])
print("Z:", best_variances[2])
print("Minimum mean Euclidean error:", best_error)
'''

#p_est, v_est, q_est, p_cov = run_ekf(np.diag([1,1,1]))
#p_est, v_est, q_est, p_cov = run_ekf(np.diag([200,25,0.1]))
p_est, v_est, q_est, p_cov = run_ekf(np.diag([60,0.8,0.1]))
#print(len(p_est), len(gt.p))

#p_est, v_est, q_est, p_cov = run_ekf(np.diag(R_lidar))
#print(len(p_est), len(gt.p))

def euclidean_distance(estimated, ground_truth):
    """
    Calculate 3D Euclidean position error at each time step.

    estimated:    N x 3 estimated positions
    ground_truth: N x 3 ground-truth positions
    """
    estimated = np.asarray(estimated)
    ground_truth = np.asarray(ground_truth)

    if estimated.shape != ground_truth.shape:
        raise ValueError("Estimated and ground-truth arrays must have matching shapes.")

    errors = estimated - ground_truth

    distances = np.linalg.norm(errors, axis=1)

    return distances

N = min(len(p_est), len(gt.p))
position_distance = euclidean_distance(p_est[:N], gt.p[:N])
print("Mean Euclidean error:", np.mean(position_distance), "m")
print("Maximum error:", np.max(position_distance), "m")
time = imu_f.t[:N]
position_error = p_est[:N] - gt.p[:N]
error_x = position_error[:, 0]
error_y = position_error[:, 1]
error_z = position_error[:, 2]
plt.figure(figsize=(12, 5))
plt.plot(time, error_x, label='X error')
plt.plot(time, error_y, label='Y error')
plt.plot(time, error_z, label='Z error')
plt.xlabel('Time (s)')
plt.ylabel('Position error (m)')
plt.title('Coordinate-wise Position Estimation Error')
plt.grid(True)
plt.legend()
plt.show()


#### 6. Results and Analysis ###################################################################

################################################################################################
# Now that we have state estimates for all of our sensor data, let's plot the results. This plot
# will show the ground truth and the estimated trajectories on the same plot. Notice that the
# estimated trajectory continues past the ground truth. This is because we will be evaluating
# your estimated poses from the part of the trajectory where you don't have ground truth!
################################################################################################
est_traj_fig = plt.figure()
ax = est_traj_fig.add_subplot(111, projection='3d')
ax.plot(p_est[:,0], p_est[:,1], p_est[:,2], label='Estimated')
ax.plot(gt.p[:,0], gt.p[:,1], gt.p[:,2], label='Ground Truth')
ax.set_xlabel('Easting [m]')
ax.set_ylabel('Northing [m]')
ax.set_zlabel('Up [m]')
ax.set_title('Ground Truth and Estimated Trajectory')
ax.set_xlim(0, 200)
ax.set_ylim(0, 200)
ax.set_zlim(-2, 2)
ax.set_xticks([0, 50, 100, 150, 200])
ax.set_yticks([0, 50, 100, 150, 200])
ax.set_zticks([-2, -1, 0, 1, 2])
ax.legend(loc=(0.62,0.77))
ax.view_init(elev=45, azim=-50)
plt.show()

################################################################################################
# We can also plot the error for each of the 6 DOF, with estimates for our uncertainty
# included. The error estimates are in blue, and the uncertainty bounds are red and dashed.
# The uncertainty bounds are +/- 3 standard deviations based on our uncertainty (covariance).
################################################################################################
error_fig, ax = plt.subplots(2, 3)
error_fig.suptitle('Error Plots')
num_gt = gt.p.shape[0]
p_est_euler = []
p_cov_euler_std = []

# Convert estimated quaternions to euler angles
for i in range(len(q_est)):
    qc = Quaternion(*q_est[i, :])
    p_est_euler.append(qc.to_euler())

    # First-order approximation of RPY covariance
    J = rpy_jacobian_axis_angle(qc.to_axis_angle())
    p_cov_euler_std.append(np.sqrt(np.diagonal(J @ p_cov[i, 6:, 6:] @ J.T)))

p_est_euler = np.array(p_est_euler)
p_cov_euler_std = np.array(p_cov_euler_std)

# Get uncertainty estimates from P matrix
p_cov_std = np.sqrt(np.diagonal(p_cov[:, :6, :6], axis1=1, axis2=2))

titles = ['Easting', 'Northing', 'Up', 'Roll', 'Pitch', 'Yaw']
for i in range(3):
    ax[0, i].plot(range(num_gt), gt.p[:, i] - p_est[:num_gt, i])
    ax[0, i].plot(range(num_gt),  3 * p_cov_std[:num_gt, i], 'r--')
    ax[0, i].plot(range(num_gt), -3 * p_cov_std[:num_gt, i], 'r--')
    ax[0, i].set_title(titles[i])
ax[0,0].set_ylabel('Meters')

for i in range(3):
    ax[1, i].plot(range(num_gt), \
        angle_normalize(gt.r[:, i] - p_est_euler[:num_gt, i]))
    ax[1, i].plot(range(num_gt),  3 * p_cov_euler_std[:num_gt, i], 'r--')
    ax[1, i].plot(range(num_gt), -3 * p_cov_euler_std[:num_gt, i], 'r--')
    ax[1, i].set_title(titles[i+3])
ax[1,0].set_ylabel('Radians')
plt.show()




import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ============================================================
# 1. CAR GEOMETRY
# Local X = forward, Y = lateral, Z = vertical
# ============================================================

def make_box(x1, x2, y1, y2, z1, z2):

    v = np.array([
        [x1,y1,z1], [x2,y1,z1], [x2,y2,z1], [x1,y2,z1],
        [x1,y1,z2], [x2,y1,z2], [x2,y2,z2], [x1,y2,z2]
    ])

    return [
        v[[0,1,2,3]], v[[4,5,6,7]],
        v[[0,1,5,4]], v[[2,3,7,6]],
        v[[1,2,6,5]], v[[0,3,7,4]]
    ]


def transform(face, position, yaw):

    R = np.array([
        [np.cos(yaw), -np.sin(yaw), 0],
        [np.sin(yaw),  np.cos(yaw), 0],
        [0, 0, 1]
    ])

    return face @ R.T + position


# Car body parts: shape, color
car_parts = [
    (make_box(-2.2, 2.2, -0.95, 0.95, 0.25, 0.85), '#D71920'),
    (make_box(-1.25, 1.15, -0.72, 0.72, 0.85, 1.45), '#168AAD'),
    (make_box(0.8, 1.15, -0.70, 0.70, 0.85, 1.35), '#BDE0FE'),
    (make_box(1.85, 2.2, -0.65, -0.35, 0.48, 0.72), '#FFF3B0'),
    (make_box(1.85, 2.2, 0.35, 0.65, 0.48, 0.72), '#FFF3B0'),
]

# Wheels
wheel_positions = [
    (-1.35, -0.95), (-1.35, 0.95),
    (1.35, -0.95), (1.35, 0.95)
]

wheel_faces = make_box(
    -0.32, 0.32, -0.16, 0.16, 0.0, 0.48
)

# ============================================================
# 2. FIGURE AND ENVIRONMENT
# ============================================================

fig = plt.figure(figsize=(13, 9), facecolor='#07111F')
ax = fig.add_subplot(111, projection='3d')
ax.set_facecolor('#07111F')

ax.set_xlim(0, 200)
ax.set_ylim(0, 200)
ax.set_zlim(-2, 4)

ax.set_xlabel('Easting [m]', color='white', labelpad=12)
ax.set_ylabel('Northing [m]', color='white', labelpad=12)
ax.set_zlabel('Altitude [m]', color='white', labelpad=12)

ax.set_title(
    'AUTONOMOUS VEHICLE TRACKING',
    color='white', fontsize=17, fontweight='bold', pad=22
)

ax.tick_params(colors='white')

# Dark 3D environment
ax.xaxis.pane.set_facecolor('#102238')
ax.yaxis.pane.set_facecolor('#102238')
ax.zaxis.pane.set_facecolor('#102238')

ax.grid(True, color='#34495E', alpha=0.4)
ax.view_init(elev=48, azim=-55)
ax.set_box_aspect((1, 1, 0.35))

# ============================================================
# 3. GROUND TRUTH PATH
# ============================================================

ax.plot(
    gt.p[:, 0], gt.p[:, 1], gt.p[:, 2],
    color='#7A9CC6', linewidth=2,
    linestyle='--', alpha=0.65,
    label='Ground Truth'
)

# ============================================================
# 4. GLOWING ESTIMATED PATH
# ============================================================

# Three layers produce a neon/glowing effect
glow_outer, = ax.plot([], [], [], color='#00A6FB',
                      linewidth=12, alpha=0.10)

glow_middle, = ax.plot([], [], [], color='#00CFFF',
                       linewidth=7, alpha=0.22)

glow_inner, = ax.plot([], [], [], color='#FFFFFF',
                      linewidth=2, alpha=0.95)

# Start and destination markers
#ax.scatter(*p_est[0], color='#00FF88',
#           s=100, marker='o', label='Start')

#ax.scatter(*p_est[-1], color='#FFB703',
#           s=130, marker='*', label='Destination')

# ============================================================
# 5. CREATE CAR OBJECTS
# ============================================================

body_objects = []

for faces, color in car_parts:

    obj = Poly3DCollection(
        faces,
        facecolors=color,
        edgecolors='#F1FAEE',
        linewidths=0.5,
        alpha=0.98
    )

    ax.add_collection3d(obj)
    body_objects.append(obj)


wheel_objects = []

for _ in wheel_positions:

    obj = Poly3DCollection(
        wheel_faces,
        facecolors='#101010',
        edgecolors='#A8A8A8',
        linewidths=0.8
    )

    ax.add_collection3d(obj)
    wheel_objects.append(obj)


# ============================================================
# 6. ANIMATION
# ============================================================


# ============================================================
# REMOVE DESTINATION MARKER
# ============================================================

# Keep only the start marker
ax.scatter(
    *p_est[0],
    color='#00FF88',
    s=100,
    marker='o',
    label='Start'
)

# ============================================================
# DYNAMIC EKF TELEMETRY PANEL
# ============================================================

# Dashboard positioned inside the figure
dashboard = fig.text(
    0.72, 0.77, '',
    color='#00FFCC',
    fontsize=10,
    family='monospace',
    verticalalignment='top',
    bbox=dict(
        boxstyle='round,pad=0.8',
        facecolor='#102238',
        edgecolor='#00CFFF',
        alpha=0.95
    )
)

# Progress indicator
progress_text = fig.text(
    0.72, 0.70, '',
    color='white',
    fontsize=10,
    family='monospace'
)

# ============================================================
# FAST ANIMATION
# ============================================================

def update(frame):

    position = p_est[frame]

    # Reveal trajectory
    x = p_est[:frame+1, 0]
    y = p_est[:frame+1, 1]
    z = p_est[:frame+1, 2]

    for line in [glow_outer, glow_middle, glow_inner]:
        line.set_data(x, y)
        line.set_3d_properties(z)

    # Vehicle heading
    if frame < len(p_est) - 1:
        direction = p_est[frame+1] - position
    elif frame > 0:
        direction = position - p_est[frame-1]
    else:
        direction = np.array([1.0, 0.0, 0.0])

    yaw = np.arctan2(direction[1], direction[0])

    # Update car body and cabin
    for obj, (faces, color) in zip(body_objects, car_parts):
        obj.set_verts([
            transform(face, position, yaw)
            for face in faces
        ])

    # Update wheels
    for obj, (wx, wy) in zip(wheel_objects, wheel_positions):
        obj.set_verts([
            transform(
                face + np.array([wx, wy, 0]),
                position,
                yaw
            )
            for face in wheel_faces
        ])

    # --------------------------------------------------------
    # EKF TELEMETRY
    # --------------------------------------------------------

    # Simulation time: timestamps are documented in milliseconds
    if frame < len(imu_f.t):
        sim_time = imu_f.t[frame] / 1000.0
    else:
        sim_time = frame

    # Estimated velocity
    if frame > 0:
        dt = (imu_f.t[frame] - imu_f.t[frame-1]) / 1000.0

        velocity = (
            p_est[frame] - p_est[frame-1]
        ) / max(dt, 1e-12)

        speed = np.linalg.norm(velocity)
    else:
        speed = 0.0

    # Ground-truth error, when available
    if frame < len(gt.p):
        error = np.linalg.norm(position - gt.p[frame])
        error_text = f'{error:8.3f} m'
    else:
        error_text = 'Unavailable'

    # Covariance statistics, if p_cov exists
    if 'p_cov' in globals() and frame < len(p_cov):
        sigma = np.sqrt(np.maximum(
            np.diag(p_cov[frame])[:3], 0
        ))
        uncertainty_text = (
            f'{sigma[0]:.3f}, {sigma[1]:.3f}, {sigma[2]:.3f} m'
        )
    else:
        uncertainty_text = 'Unavailable'

    dashboard.set_text(
        "       EKF TELEMETRY\n"
        "-----------------------------\n"
        f"Time       : {sim_time:8.2f} s\n"
        f"Position X : {position[0]:8.2f} m\n"
        f"Position Y : {position[1]:8.2f} m\n"
        f"Position Z : {position[2]:8.2f} m\n"
        f"Speed      : {speed:8.2f} m/s\n"
        f"GT Error   : {error_text}\n"
        f"1-sigma XYZ: {uncertainty_text}"
    )

    progress_text.set_text(
        f"TRAJECTORY PROGRESS: "
        f"{100 * (frame+1) / len(p_est):.1f}%"
    )

    return (
        [glow_outer, glow_middle, glow_inner,
         dashboard, progress_text]
        + body_objects + wheel_objects
    )


# ============================================================
# RUN FASTER ANIMATION
# ============================================================

ani = FuncAnimation(
    fig,
    update,
    frames=len(p_est),
    interval=1,       # Previously 30 ms
    blit=False,
    repeat=True,
    cache_frame_data=False
)

plt.tight_layout()
plt.show()

# Save faster video
ani.save('EKF_fast_telemetry.mp4', writer='ffmpeg',
          fps=60, dpi=150)




#### 7. Submission #############################################################################

################################################################################################
# Now we can prepare your results for submission to the Coursera platform. Uncomment the
# corresponding lines to prepare a file that will save your position estimates in a format
# that corresponds to what we're expecting on Coursera.
################################################################################################

# Pt. 1 submission
'''
p1_indices = [9000, 9400, 9800, 10200, 10600]
p1_str = ''
for val in p1_indices:
    for i in range(3):
        p1_str += '%.3f ' % (p_est[val, i])
with open('pt1_submission.txt', 'w') as file:
    file.write(p1_str)
'''

# Pt. 2 submission
'''
p2_indices = [9000, 9400, 9800, 10200, 10600]
p2_str = ''
for val in p2_indices:
     for i in range(3):
         p2_str += '%.3f ' % (p_est[val, i])
with open('pt2_submission.txt', 'w') as file:
     file.write(p2_str)
'''
# Pt. 3 submission
p3_indices = [6800, 7600, 8400, 9200, 10000]
p3_str = ''
for val in p3_indices:
     for i in range(3):
         p3_str += '%.3f ' % (p_est[val, i])
with open('pt3_submission.txt', 'w') as file:
     file.write(p3_str)
