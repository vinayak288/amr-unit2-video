# -*- coding: utf-8 -*-
"""
Complete narration script, beat structure, and sound cue sheet for:
AUTONOMOUS MOBILE ROBOTS - COMPLETE UNIT II EXPLAINED
Strictly grounded in Dr. Rakesh P. Tapaskar's 26EARE301 Unit-II Study Notes (KLE Technological University).
"""

SCENES = [
    # =========================================================================
    # OPENING TITLE ANIMATION
    # =========================================================================
    {
        "id": "s00_intro",
        "chapter": 1,
        "section": "Opening",
        "title": "Autonomous Mobile Robots — Complete Unit II Explained",
        "beats": [
            {
                "id": "b01",
                "cue": "logo_title",
                "sfx": "whoosh",
                "pause_after": 0.6,
                "text": "Welcome to Autonomous Mobile Robots, Complete Unit Two Explained. Based on the twenty six E A R E three zero one study notes, we are going to bring every concept, diagram, equation, and numerical problem in Unit Two to life in three D."
            },
            {
                "id": "b02",
                "cue": "story_arc",
                "sfx": "chime",
                "pause_after": 0.7,
                "text": "Unit Two tells one continuous engineering story. First, a mobile robot builds a map of an unknown floor. Second, it plans safe routes and avoids obstacles while driving. And third, a navigation architecture coordinates tasks, fleets, and safety into a complete industrial system."
            },
        ],
    },

    # =========================================================================
    # CHAPTER 1: MAPPING AND OCCUPANCY GRID METHODS (PDF Chapter 4)
    # =========================================================================
    {
        "id": "s01_ch1_intro",
        "chapter": 1,
        "section": "Chapter 1",
        "title": "Chapter 1: Mapping and Occupancy Grid Methods",
        "beats": [
            {
                "id": "b01",
                "cue": "chapter_card",
                "sfx": "whoosh",
                "pause_after": 0.5,
                "text": "Chapter One: Mapping and Occupancy Grid Methods."
            },
            {
                "id": "b02",
                "cue": "why_map",
                "sfx": "lidar_scan",
                "pause_after": 0.5,
                "text": "Why does a robot need a map? Simply put, a map, denoted m, is the robot's memory of its environment. Without a map, a robot can only react blindly to what its sensors see right at this instant."
            },
            {
                "id": "b03",
                "cue": "map_three_uses",
                "sfx": "chime",
                "pause_after": 0.6,
                "text": "With a map, the robot unlocks three critical capabilities: localization, comparing sensor scans to find its pose; path planning, searching for a safe route; and mission execution, naming real places like, go to dock three. If the robot's poses are already known, we call this mapping with known poses. If both the map and the poses are unknown, the problem becomes SLAM."
            },
        ],
    },

    {
        "id": "s02_metric_topo_hybrid",
        "chapter": 1,
        "section": "1.2 - 1.3",
        "title": "Metric, Topological, and Hybrid Maps",
        "beats": [
            {
                "id": "b01",
                "cue": "metric_map",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Let us compare the two fundamental map types inside the same warehouse. A metric map stores the exact geometry of the world in a single global coordinate frame: exact x and y positions of walls, aisle widths like three point five meters, and free space. Occupancy grids, landmark maps, and point clouds are all metric maps."
            },
            {
                "id": "b02",
                "cue": "topo_map",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "A topological map, by contrast, works like a metro route map. It stores only places as nodes, such as Dock, Junction, Aisle One, Aisle Two, and Packing, along with traversable links as edges. It tells the robot that the dock connects to the junction, without storing exact coordinates."
            },
            {
                "id": "b03",
                "cue": "metric_topo_table",
                "sfx": "lock",
                "pause_after": 0.6,
                "text": "Notice the trade-off. Metric maps offer high geometric accuracy for fine paths and precise docking, but consume large memory and suffer from drift. Topological maps require minimal memory and plan routes instantly across a whole campus or multi-floor building, but cannot guide precise motion on their own. Remember the key rule: Metric answers, where exactly? Topological answers, how are places connected?"
            },
            {
                "id": "b04",
                "cue": "hybrid_map",
                "sfx": "chime",
                "pause_after": 0.7,
                "text": "Real industrial robots combine both into a hybrid map. At the top level, a lightweight topological graph links rooms and corridors. Zoom inside any node, and the robot keeps a local metric grid for accurate obstacle avoidance and precision docking."
            },
        ],
    },

    {
        "id": "s03_occupancy_lidar",
        "chapter": 1,
        "section": "1.4 - 1.5",
        "title": "Occupancy Grid Mapping & LiDAR Scanning",
        "beats": [
            {
                "id": "b01",
                "cue": "unknown_world",
                "sfx": "lidar_scan",
                "pause_after": 0.5,
                "text": "Now imagine our autonomous mobile robot entering a completely unknown warehouse. To map it, an occupancy grid divides the floor into tiny square cells, typically five centimeters wide. Every cell m sub i stores one probability, p of m sub i."
            },
            {
                "id": "b02",
                "cue": "grid_building",
                "sfx": "lidar_scan",
                "pause_after": 0.5,
                "text": "A probability of one means certainly an obstacle, shown in dark red or black. Zero means certainly free space, shown in white. And zero point five means unknown, shown in grey. The grid uses two simplifying assumptions: the world is static, and each cell is independent of its neighbours."
            },
            {
                "id": "b03",
                "cue": "inverse_sensor_model",
                "sfx": "chime",
                "pause_after": 0.7,
                "text": "Watch a single LiDAR laser beam in close-up. This link between a sensor reading and grid cells is called the inverse sensor model, p of m sub i given z sub t and x sub t. Cells the beam passes right through are marked free, lowering p. The cell where the beam stops is marked occupied, raising p. And cells hidden beyond the obstacle are unobserved, so they keep their old value."
            },
        ],
    },

    {
        "id": "s04_log_odds_numerical",
        "chapter": 1,
        "section": "1.6 + Worked Example",
        "title": "Bayesian Update in Log-Odds Form",
        "beats": [
            {
                "id": "b01",
                "cue": "log_odds_intro",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Every scan updates cell probabilities using Bayes' rule. However, multiplying probabilities repeatedly is slow and numerically unstable near zero and one. Instead, occupancy grids store the log-odds l, equal to the natural log of p divided by one minus p."
            },
            {
                "id": "b02",
                "cue": "log_odds_formulas",
                "sfx": "lock",
                "pause_after": 0.5,
                "text": "Look how clean the Bayesian update becomes in log-odds form: l sub t equals l sub t minus one, plus l inverse, minus l zero. Here, l zero is the prior log-odds, which equals zero when the prior probability is zero point five, making the last term vanish! To read the map later, we convert back: p equals one minus, one over one plus e to the power l. Updates become simple fast additions, values never get stuck at zero or one, and evidence from hits and misses accumulates fairly."
            },
            {
                "id": "b03",
                "cue": "worked_example_setup",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Let us solve the exact examination numerical step by step. A cell starts unknown with p equals zero point five, so l zero equals zero. Our sensor model gives p equals zero point eight for a hit, and p equals zero point three for a miss. Suppose the cell observes three readings: hit, miss, and hit."
            },
            {
                "id": "b04",
                "cue": "worked_example_calc1",
                "sfx": "chime",
                "pause_after": 0.4,
                "text": "First, compute the inverse sensor log-odds. l hit equals natural log of zero point eight over zero point two, which is one point three eight six. l miss equals natural log of zero point three over zero point seven, which is minus zero point eight four seven."
            },
            {
                "id": "b05",
                "cue": "worked_example_calc2",
                "sfx": "success",
                "pause_after": 0.6,
                "text": "Now add sequentially. After the first hit: l equals zero plus one point three eight six, giving p equal to zero point eight zero. After the miss: one point three eight six minus zero point eight four seven equals zero point five three nine, lowering p to zero point six three. After the second hit: zero point five three nine plus one point three eight six equals one point nine two five."
            },
            {
                "id": "b06",
                "cue": "worked_example_sanity_mistakes",
                "sfx": "alert",
                "pause_after": 0.7,
                "text": "Converting back: p equals one minus one over one plus e to the one point nine two five, which equals zero point eight seven three. Since zero point eight seven three is greater than zero point five, the cell is marked occupied. Quick sanity check: two hits outweigh one miss, so zero point eight seven three must exceed the single-hit value of zero point eight zero, and it does! Avoid three common exam mistakes: never add raw probabilities directly, never forget l zero when prior is not zero point five, and always convert back to p at the end."
            },
        ],
    },

    {
        "id": "s05_slam_loop_closure",
        "chapter": 1,
        "section": "1.7 - 1.8",
        "title": "SLAM and Loop Closure",
        "beats": [
            {
                "id": "b01",
                "cue": "slam_formula",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "So far we assumed the robot knew its exact pose. In unknown environments, we face the classic chicken-and-egg problem of SLAM, Simultaneous Localization and Mapping. To build a map, the robot needs its pose; to know its pose, it needs a map. SLAM estimates both together from controls u and measurements z using the joint posterior: p of x one to t and m, given z one to t and u one to t. Full SLAM estimates the entire trajectory plus the map, whereas online SLAM estimates only the current pose and the map."
            },
            {
                "id": "b02",
                "cue": "slam_drift",
                "sfx": "servo",
                "pause_after": 0.5,
                "text": "Watch what happens as our robot drives around a large warehouse loop relying on wheel odometry. Tiny wheel slip and heading errors accumulate over time. Notice how the predicted robot pose and the mapped aisle walls slowly drift away from reality, creating misaligned double walls."
            },
            {
                "id": "b03",
                "cue": "loop_closure_snap",
                "sfx": "success",
                "pause_after": 0.7,
                "text": "Now watch the magic of loop closure. As the robot completes the loop and returns to the starting junction, its LiDAR recognises a familiar rack and landmark it mapped earlier. Immediately, loop closure adds a strong constraint between its current pose and that earlier pose, snapping the accumulated drift back into alignment all along the entire trajectory!"
            },
        ],
    },

    {
        "id": "s06_ekf_vs_graphslam",
        "chapter": 1,
        "section": "1.9",
        "title": "EKF-SLAM vs GraphSLAM",
        "beats": [
            {
                "id": "b01",
                "cue": "ekf_slam",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "How do algorithms actually solve SLAM? E K F SLAM places the robot pose and every landmark into one giant state vector with one covariance matrix, running a recursive Extended Kalman Filter: predict using the motion model, then correct with each landmark observation. However, cost grows quadratically as n squared with n landmarks, linearisation errors creep in, and any wrong data association becomes permanent."
            },
            {
                "id": "b02",
                "cue": "graph_slam",
                "sfx": "lock",
                "pause_after": 0.5,
                "text": "GraphSLAM takes a completely different, spring-network view. Every robot pose x zero through x four and every landmark m one through m three is a node. Every odometry step u and sensor observation z becomes an elastic edge, like a mechanical spring. A batch least-squares optimiser then relaxes all nodes to find the configuration that stretches the springs the least."
            },
            {
                "id": "b03",
                "cue": "slam_compare_table",
                "sfx": "chime",
                "pause_after": 0.7,
                "text": "Because the graph is sparse, GraphSLAM scales effortlessly to massive warehouses and powers modern tools like slam toolbox and Google Cartographer, while E K F SLAM remains great for small landmark maps and foundational teaching."
            },
        ],
    },

    {
        "id": "s07_features_ch1_rev",
        "chapter": 1,
        "section": "1.10 + Ch 1 Summary",
        "title": "Feature Extraction & Chapter 1 Revision",
        "beats": [
            {
                "id": "b01",
                "cue": "lidar_camera_features",
                "sfx": "lidar_scan",
                "pause_after": 0.5,
                "text": "Instead of storing millions of grid cells, feature-based maps extract distinctive geometric landmarks. From two D LiDAR, algorithms like split-and-merge and RANSAC line fitting extract straight walls, corners where lines meet, and cylindrical pillars. From cameras, keypoints such as O R B and SIFT corners match frames, while AprilTags provide instant, exact fiducial landmarks."
            },
            {
                "id": "b02",
                "cue": "structured_vs_unstructured",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "In structured factories and warehouses with straight walls and racks, line features shine. In unstructured outdoors and farms with irregular shapes, occupancy grids, point clouds, or visual keypoints work best. A great feature is always distinctive, repeatable across viewpoints, and cheap to detect."
            },
            {
                "id": "b03",
                "cue": "ch1_revision",
                "sfx": "success",
                "pause_after": 0.8,
                "text": "Let us lock in Chapter One before moving on. Metric maps store exact geometry; topological maps store connectivity; hybrid maps combine both. Occupancy grids update beliefs through additive log-odds. SLAM solves pose and map jointly, with loop closure removing drift. GraphSLAM scales via sparse spring optimisation, and features summarise structured scenes. Now that the robot has a map, let us teach it how to plan a path."
            },
        ],
    },

    # =========================================================================
    # CHAPTER 2: PATH PLANNING FOR MOBILE ROBOTS (PDF Chapter 5)
    # =========================================================================
    {
        "id": "s08_ch2_hierarchy_graph",
        "chapter": 2,
        "section": "Chapter 2 · 2.1 - 2.2",
        "title": "Chapter 2: Path Planning — Global, Local & Graphs",
        "beats": [
            {
                "id": "b01",
                "cue": "ch2_title",
                "sfx": "whoosh",
                "pause_after": 0.5,
                "text": "Chapter Two: Path Planning for Mobile Robots."
            },
            {
                "id": "b02",
                "cue": "global_local_hierarchy",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "A mobile robot plans at two coordinated levels. The global planner uses the complete map to find an optimal route, running slowly at roughly one hertz and assuming the map is accurate. Meanwhile, the local planner watches live LiDAR costmaps right around the robot at ten to twenty hertz, steering smoothly around unmapped surprises like walking workers or rolling trolleys. Finally, a fast fifty hertz controller converts velocity commands v and omega into wheel motor speeds."
            },
            {
                "id": "b03",
                "cue": "graph_grids",
                "sfx": "lock",
                "pause_after": 0.6,
                "text": "To search a map mathematically, graph-based planners convert space into nodes and weighted edges representing distance, time, or energy. A topological map is already a graph. An occupancy grid becomes a graph by connecting each free cell to its four or eight neighbours, where straight steps cost one unit and diagonal steps cost square root of two."
            },
        ],
    },

    {
        "id": "s09_dijkstra_demo",
        "chapter": 2,
        "section": "2.3 + Worked Example",
        "title": "Dijkstra's Algorithm & Step-by-Step Table",
        "beats": [
            {
                "id": "b01",
                "cue": "dijkstra_ripple",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Dijkstra's algorithm guarantees the lowest-cost path from start to every node when edge costs are non-negative. Think of a water ripple expanding evenly outward, always expanding the cheapest unexpanded node next. Every neighbour edge is tested using the relaxation formula: d of v equals the minimum of d of v, and d of u plus edge weight w of u, v."
            },
            {
                "id": "b02",
                "cue": "dijkstra_ex_init",
                "sfx": "chime",
                "pause_after": 0.4,
                "text": "Let us trace the exact exam worked example from node S to goal G. Initially, S has cost zero and P, Q, R, and G are infinity. Step one: we expand S at cost zero, relaxing P to four and Q to one."
            },
            {
                "id": "b03",
                "cue": "dijkstra_ex_steps23",
                "sfx": "lock",
                "pause_after": 0.4,
                "text": "Step two: Q is cheapest at one, so we expand Q. Notice P drops from four to three via S to Q to P! R becomes six, and G gets an initial estimate of nine. Step three: expand P at three. Now R relaxes from six down to four via P."
            },
            {
                "id": "b04",
                "cue": "dijkstra_ex_steps45",
                "sfx": "success",
                "pause_after": 0.5,
                "text": "Step four: expand R at four. R plus three gives seven, relaxing G from nine down to seven! Step five: G is finally the cheapest unexpanded node, so we expand G at seven and stop. Tracing parents backward reveals the true shortest path: S to Q to P to R to G, total cost seven."
            },
            {
                "id": "b05",
                "cue": "dijkstra_mistake",
                "sfx": "alert",
                "pause_after": 0.6,
                "text": "Watch out for the classic exam mistake: never stop when the goal is first reached at cost nine! Always wait until the goal is actually expanded, because a cheaper route of cost seven can still arrive later."
            },
        ],
    },

    {
        "id": "s10_astar_comparison",
        "chapter": 2,
        "section": "2.4",
        "title": "The A* (A-Star) Algorithm",
        "beats": [
            {
                "id": "b01",
                "cue": "astar_formula",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Because Dijkstra searches equally in all directions, it wastes precious computation exploring nodes pointing away from the goal. A star solves this by adding a heuristic estimate h of n to the known path cost g of n, always expanding the node with the smallest f of n equals g of n plus h of n."
            },
            {
                "id": "b02",
                "cue": "astar_vs_dijkstra_grid",
                "sfx": "success",
                "pause_after": 0.6,
                "text": "Compare them on the exact same obstacle grid. Dijkstra expands two hundred seventy seven cells blindly in every direction. A star uses Euclidean straight-line distance to pull the search directly toward the star goal, expanding only one hundred nineteen cells while finding the exact same optimal path! Remember: if h never overestimates true remaining cost, it is admissible, guaranteeing optimality. Use Euclidean distance for eight-connected grids, Manhattan distance for four-connected grids, and note that setting h to zero turns A star right back into Dijkstra."
            },
        ],
    },

    {
        "id": "s11_rrt_rrtstar",
        "chapter": 2,
        "section": "2.5",
        "title": "Sampling-Based Planning: RRT and RRT*",
        "beats": [
            {
                "id": "b01",
                "cue": "rrt_growth",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Grids explode in memory when spaces are huge or high-dimensional, such as a car-like robot with heading or a multi-joint arm. Rapidly-exploring Random Trees, or R R T, skip grids completely. Starting from the robot pose, R R T picks a random point, finds the nearest existing tree node, takes a short collision-free step toward it, and periodically samples the goal directly until a branch connects."
            },
            {
                "id": "b02",
                "cue": "rrt_star_rewire",
                "sfx": "success",
                "pause_after": 0.7,
                "text": "R R T is probabilistically complete, meaning its chance of finding a path approaches one as samples grow, but its first red solution is jagged and suboptimal. R R T star upgrades the algorithm with two smart steps: choosing the cheapest nearby parent for each new node, and rewiring neighbouring branches through that node whenever it lowers cost, smoothly converging toward the optimal trajectory."
            },
        ],
    },

    {
        "id": "s12_potential_field",
        "chapter": 2,
        "section": "2.6 + Worked Example",
        "title": "Potential Field Method & Worked Example",
        "beats": [
            {
                "id": "b01",
                "cue": "pf_concept",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "The potential field method treats the robot like a charged particle. The goal creates a smooth attractive valley pulling the robot forward, while every obstacle creates a sharp repulsive hill pushing it away. At every instant, the robot moves along the resultant force F equals minus gradient of U, combining F attractive and F repulsive."
            },
            {
                "id": "b02",
                "cue": "pf_equations",
                "sfx": "lock",
                "pause_after": 0.5,
                "text": "Here are the exact equations: F attractive equals minus k attractive times q minus q goal, growing linearly with distance. Inside an obstacle's influence radius rho zero, the repulsive force magnitude equals eta times one over rho minus one over rho zero, multiplied by one over rho squared, and drops to zero beyond rho zero."
            },
            {
                "id": "b03",
                "cue": "pf_worked_example",
                "sfx": "success",
                "pause_after": 0.5,
                "text": "Let us compute the worked example. A robot sits at one comma one meters, heading to a goal at five comma four meters, with k attractive equal to one. Subtracting gives F attractive equals four comma three, a magnitude of five units pointing straight at the goal. Meanwhile, an obstacle lies zero point five meters away, with rho zero equals one meter and eta equals one. Substituting gives F repulsive magnitude equal to one times two minus one times four, which equals four units pushing directly away from the obstacle."
            },
            {
                "id": "b04",
                "cue": "pf_limitations",
                "sfx": "alert",
                "pause_after": 0.7,
                "text": "Potential fields are fast and smooth, yet suffer from three famous limitations: local minima, such as inside a U-shaped obstacle where attraction and repulsion cancel to zero; oscillations inside narrow corridors; and unreachable goals sitting too close to an obstacle. Engineers overcome these using random-walk escapes, local-minimum-free navigation functions, or running potential fields strictly locally underneath a global planner."
            },
        ],
    },

    {
        "id": "s13_dwa",
        "chapter": 2,
        "section": "2.7 + Worked Example",
        "title": "Dynamic Window Approach (DWA)",
        "beats": [
            {
                "id": "b01",
                "cue": "dwa_spaces",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Unlike potential fields, the Dynamic Window Approach, or D W A, searches directly in executable velocity space, linear velocity v and angular velocity omega. Every candidate pair lies in the intersection of three sets: V s, all robot velocity limits; V a, admissible velocities that can brake safely before any obstacle; and V d, the dynamic window reachable within the next control period given acceleration limits."
            },
            {
                "id": "b02",
                "cue": "dwa_objective_example",
                "sfx": "success",
                "pause_after": 0.7,
                "text": "Each candidate arc inside V d is simulated forward and scored by G of v and omega equals alpha heading plus beta distance plus gamma velocity, balancing goal alignment, obstacle clearance, and speed. Consider the numerical example: at current speed v equals zero point five meters per second, with acceleration limit zero point five meters per second squared and a zero point two five second control period, velocity can change by plus or minus zero point one two five, giving an exact dynamic window from zero point three seven five to zero point six two five meters per second."
            },
        ],
    },

    {
        "id": "s14_costmaps_nav2_rev",
        "chapter": 2,
        "section": "2.8 - 2.9 + Ch 2 Summary",
        "title": "Costmaps, ROS 2 Nav2 & Chapter 2 Revision",
        "beats": [
            {
                "id": "b01",
                "cue": "costmap_layers",
                "sfx": "lock",
                "pause_after": 0.5,
                "text": "Planners do not plan directly on raw black-and-white maps; they read a layered costmap storing values from zero for free space up to two hundred fifty four for lethal obstacles. First comes the static layer from the saved map. Second, the obstacle layer stamps live LiDAR hits. Third, the inflation layer expands costs around every obstacle by the robot's radius plus a safety margin, allowing planners to treat the robot as a single point while hugging the center of aisles."
            },
            {
                "id": "b02",
                "cue": "ros2_nav2",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "In the ROS Two Navigation Stack, known as Nav Two, a Behaviour Tree Navigator orchestrates everything: A M C L localises the robot, the Planner Server runs NavFn with Dijkstra or A star over the global costmap, the Controller Server runs D W B, a D W A variant, over the local costmap, and recovery behaviours like spinning, backing up, or clearing costmaps rescue stuck robots."
            },
            {
                "id": "b03",
                "cue": "planner_comparison_ch2_rev",
                "sfx": "success",
                "pause_after": 0.8,
                "text": "Here is your Chapter Two exam summary. Use Dijkstra or A star for optimal graph search, remembering f equals g plus h. Choose R R T or R R T star for high-dimensional spaces. Use potential fields or D W A for fast local obstacle avoidance, stack costmap layers to inflate safety margins, and coordinate everything inside Nav Two. Next, let us scale up from one moving robot to entire autonomous factories."
            },
        ],
    },

    # =========================================================================
    # CHAPTER 3: AUTONOMOUS NAVIGATION & MISSION EXECUTION (PDF Chapter 6)
    # =========================================================================
    {
        "id": "s15_ch3_architectures",
        "chapter": 3,
        "section": "Chapter 3 · 3.1 - 3.3",
        "title": "Chapter 3: Navigation Architectures",
        "beats": [
            {
                "id": "b01",
                "cue": "ch3_title",
                "sfx": "whoosh",
                "pause_after": 0.5,
                "text": "Chapter Three: Autonomous Navigation and Mission Execution."
            },
            {
                "id": "b02",
                "cue": "arch_reactive_delib",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "A navigation architecture defines how sensing, planning, and acting connect. Reactive architectures link Sense directly to Act with fast rules, like obstacle on the left, turn right. With no map, they respond in milliseconds like a cleaning robot, yet easily trap in dead ends. Deliberative architectures insert Model and Plan between Sense and Act, like the classic Shakey robot. They find optimal routes on the map, but react slowly over seconds when the world changes suddenly."
            },
            {
                "id": "b03",
                "cue": "arch_hybrid_table",
                "sfx": "lock",
                "pause_after": 0.7,
                "text": "Industrial A M Rs solve both challenges using a three-layer hybrid architecture. A slow deliberative layer handles global mapping and route planning. A fast reactive layer dodges people, forklifts, and dropped cartons in milliseconds. Sitting in between, an executive sequencer layer breaks missions into steps, switches behaviours, and manages docking and failure recovery."
            },
        ],
    },

    {
        "id": "s16_behaviour_fsm",
        "chapter": 3,
        "section": "3.4 - 3.6",
        "title": "Behaviour-Based Navigation, Task Planning & FSMs",
        "beats": [
            {
                "id": "b01",
                "cue": "behaviour_based",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "In behaviour-based navigation, modular behaviours like go-to-goal, avoid-obstacle, follow-wall, and dock run in parallel. Under arbitration, known as Brooks' subsumption architecture, higher-priority behaviours suppress lower ones: avoid-obstacle instantly overrides go-to-goal near hazards. Under command fusion, or motor schemas, every behaviour outputs a velocity vector blended into a smooth weighted sum."
            },
            {
                "id": "b02",
                "cue": "fsm_mission_run",
                "sfx": "servo",
                "pause_after": 0.5,
                "text": "To execute a factory mission like moving pallet seventeen from the inbound dock to rack B four, the executive breaks the mission into tasks and navigation actions using a Finite State Machine or Behaviour Tree. Watch our robot cycle live through Idle, Go To Pick, Load, Go To Drop, and Unload."
            },
            {
                "id": "b03",
                "cue": "fsm_recovery",
                "sfx": "alert",
                "pause_after": 0.7,
                "text": "Notice what happens when a dropped crate blocks the aisle or battery dips low: the Finite State Machine transitions smoothly into the Recovery branch—replanning around the obstacle, waiting, alerting the fleet manager, or routing to a charger before resuming the mission."
            },
        ],
    },

    {
        "id": "s17_fleet_vda5050",
        "chapter": 3,
        "section": "3.7 - 3.8",
        "title": "Multi-AMR Fleet Management & VDA 5050",
        "beats": [
            {
                "id": "b01",
                "cue": "fleet_orchestration",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "When dozens of mobile robots share a warehouse, a central fleet manager bridges the Warehouse Management System and individual A M R navigation stacks. Watch its four core responsibilities in action: task allocation based on distance, battery, and payload; traffic management reserving intersections and narrow aisles to prevent collisions and deadlocks; smart charging management during idle windows; and facility integration with automated roller doors, lifts, and conveyors."
            },
            {
                "id": "b02",
                "cue": "vda5050",
                "sfx": "success",
                "pause_after": 0.7,
                "text": "Traditionally, robots from different manufacturers could not share one controller. The open V D A fifty fifty interface standardizes communication—sending tasks and routes downward, while reporting live pose, status, and battery upward—allowing mixed-vendor fleets to operate seamlessly under a single fleet manager."
            },
        ],
    },

    {
        "id": "s18_safety_stopping",
        "chapter": 3,
        "section": "3.9 + Worked Example",
        "title": "Industrial Safety & Stopping Distance",
        "beats": [
            {
                "id": "b01",
                "cue": "safety_fields",
                "sfx": "alert",
                "pause_after": 0.5,
                "text": "Because A M Rs work directly beside human operators, industrial safety relies on multiple independent layers. The anchor is a safety-rated laser scanner projecting two dynamic zones ahead of the robot: an outer amber warning field that slows the vehicle down, and an inner red protective field that triggers an immediate hardware stop. Crucially, the protective field expands with speed so it always exceeds the robot's stopping distance."
            },
            {
                "id": "b02",
                "cue": "stopping_distance_calc",
                "sfx": "success",
                "pause_after": 0.5,
                "text": "Let us verify this with the stopping distance formula: d stop equals v times t r, plus v squared over two a. Suppose an A M R travels at v equals one point five meters per second, with reaction time t r equals zero point two seconds and braking deceleration a equals one point zero meters per second squared. Substituting gives zero point three zero meters of reaction distance plus one point one two five meters of braking distance, totaling one point four two five meters. Therefore, the protective field must extend at least one point five meters ahead, plus a safety margin."
            },
            {
                "id": "b03",
                "cue": "safety_8_layers",
                "sfx": "lock",
                "pause_after": 0.7,
                "text": "Beyond safety LiDAR, eight layers protect every facility: bumpers and three D cameras catching overhanging forks, hardwired E-stops and safe torque off brakes, software speed zones and costmap inflation, fleet lane markings, warning lights and projected path arrows, all certified under standards I S O three six nine one dash four, I S O one three eight four nine performance level d, and I E C six one four nine six."
            },
        ],
    },

    {
        "id": "s19_apps_trends_ch3_rev",
        "chapter": 3,
        "section": "3.10 - 3.11 + Ch 3 Summary",
        "title": "Industrial Applications, Emerging Trends & Summary",
        "beats": [
            {
                "id": "b01",
                "cue": "auto_assembly_apps",
                "sfx": "servo",
                "pause_after": 0.5,
                "text": "Here we see an A M R transporting precision components directly along an automobile assembly line, feeding robotic welding and assembly stations just in time. Across industries, A M Rs power goods-to-person warehousing, logistics tuggers and cross-docking, manufacturing line-side delivery, and even hospital and airport service fleets."
            },
            {
                "id": "b02",
                "cue": "emerging_trends",
                "sfx": "chime",
                "pause_after": 0.5,
                "text": "Looking ahead, four emerging trends are transforming mobile robotics: deep reinforcement and imitation learning for crowded navigation, semantic maps that recognize pallets and walkways rather than plain occupancy, mobile manipulators combining arms with A M Rs, and cloud five G digital twins validating mixed V D A fifty fifty fleets before deployment."
            },
            {
                "id": "b03",
                "cue": "ch3_revision",
                "sfx": "success",
                "pause_after": 0.8,
                "text": "Chapter Three summary: Hybrid three-layer architectures pair slow global plans with fast reactive safety. Behaviours combine via arbitration or command fusion, missions execute through Finite State Machines with recovery, fleet managers coordinate multi-robot traffic via V D A fifty fifty, and layered safety guarantees human protection."
            },
        ],
    },

    # =========================================================================
    # EXAMINATION REVISION & CONCLUSION
    # =========================================================================
    {
        "id": "s20_exam_revision_outro",
        "chapter": 4,
        "section": "Exam Revision & Conclusion",
        "title": "Master Exam Formula Sheet & Final Conclusion",
        "beats": [
            {
                "id": "b01",
                "cue": "master_formula_sheet",
                "sfx": "lock",
                "pause_after": 0.6,
                "text": "Before your exam, lock in all nine Unit Two equations on one screen: log-odds and probability conversion, additive occupancy update, the SLAM posterior, Dijkstra edge relaxation, A star f equals g plus h, attractive and repulsive potential fields, the D W A velocity objective, and stopping distance."
            },
            {
                "id": "b02",
                "cue": "exam_strategy",
                "sfx": "chime",
                "pause_after": 0.6,
                "text": "Remember the four high-scoring exam moves for every theory question: define the term precisely, sketch a neat labelled diagram, state the governing equation or steps, and conclude with what capability it gives the robot. For every numerical: list givens with units, write the formula, substitute carefully, compute, and run a one-line sanity check."
            },
            {
                "id": "b03",
                "cue": "final_outro",
                "sfx": "success",
                "pause_after": 1.2,
                "text": "From unknown floor to occupancy grid, from graph search and D W A to coordinated safe fleets, you now understand the entire brain of an Autonomous Mobile Robot. Best of luck on your Unit Two examination!"
            },
        ],
    },
]
