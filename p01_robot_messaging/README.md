# Parcel Delivery Messaging System (ROS 2)

**Type:** Simulation | **Tools:** ROS 2 Humble, Python, Ubuntu 22.04

This is my first ROS 2 simulation project. A virtual delivery robot and a dispatcher (the office) talk to each other. I send an order from the terminal, the dispatcher puts it in a queue, and the robot delivers it while reporting its progress, battery and state.

There is no 3D robot in this project. The movement is simulated with distance and time, so the focus is on how ROS 2 programs communicate.

## What I used from ROS 2

| ROS 2 feature | Name in my project | What it does |
|---|---|---|
| Topic | `/robot_status` | The robot shares its battery, state and parcels delivered every second |
| Service | `/add_task` | I send an order and get one reply |
| Action | `/deliver_parcel` | The robot does the delivery and sends progress until it finishes |
| Custom interfaces | `p01_interfaces` | Defines the data that both programs share |
| Launch file | `demo.launch.py` | Starts both programs with one command |

## How it works

1. I send an order with a destination and a distance.
2. The dispatcher checks the order and adds it to the queue.
3. The dispatcher sends the first order to the robot.
4. The robot checks that it has enough battery. It uses 1.5% for every metre.
5. If the battery is too low, the robot refuses and the dispatcher tries again later.
6. If the battery is enough, the robot travels at 1 metre per second and sends its progress.
7. After the delivery, the robot recharges at 2% per second.

The robot is always in one of three states: `IDLE`, `DELIVERING` or `CHARGING`.

## How I ran it

### Step 1: Download the project

```bash
git clone https://github.com/Gokul123345678/virtual-ros2-parcel-delivery-system.git
cd virtual-ros2-parcel-delivery-system
```

### Step 2: Build it

```bash
source /opt/ros/humble/setup.bash
colcon build
```

### Step 3: Load ROS 2 and the project

I run this in every new terminal, from the project folder:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
```

### Step 4: Start the robot and the dispatcher (terminal 1)

```bash
ros2 launch p01_robot_messaging demo.launch.py
```

### Step 5: Watch the battery and state (terminal 2)

```bash
ros2 topic echo /robot_status
```

### Step 6: Send an order (terminal 3)

```bash
ros2 service call /add_task p01_interfaces/srv/AddTask "{destination: Library, distance_m: 10.0}"
```

### Step 7: See how the programs are connected (terminal 4)

```bash
rqt_graph
```

## My results

The dispatcher accepted my order and replied:

```text
accepted=True, message='Added', queue_length=1
```

Terminal 1 then shows the progress up to 100%, followed by:

```text
Parcel delivered to Library
```

With these settings, a 10 metre delivery takes about 10 seconds and uses 15% of the battery.

## A problem I solved

My first order failed with `invalid choice: '/add_task'`. I had left out the word `call`. The correct form is `ros2 service call`, followed by the service name, its type and the data.

## Known limitation

A delivery longer than about 66 metres needs more than a full battery, so the robot always refuses it. The dispatcher keeps retrying that order, which blocks the orders behind it.

## Project structure

```text
virtual-ros2-parcel-delivery-system/
├── README.md
├── p01_interfaces/
│   ├── action/DeliverParcel.action
│   ├── msg/RobotStatus.msg
│   ├── srv/AddTask.srv
│   ├── CMakeLists.txt
│   └── package.xml
└── p01_robot_messaging/
    ├── launch/demo.launch.py
    ├── p01_robot_messaging/
    │   ├── delivery_robot.py
    │   └── dispatcher.py
    ├── package.xml
    ├── setup.cfg
    └── setup.py
```

## What I want to add next

- Reject orders that are too long for a full battery
- Add a second robot and let the dispatcher choose the one with more battery
- Replace the simulated movement with a robot in Gazebo using Nav2

## Author

**Gokul Parthasarathy**, MSc Artificial Intelligence and Robotics

GitHub: [Gokul123345678](https://github.com/Gokul123345678)
