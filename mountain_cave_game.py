"""
Panda3D PS2-Era Style Mountain Cave Game
=========================================
A simple 3D game with primitive graphics reminiscent of PS2 era.
Features:
- Low-poly mountain with cave entrance
- Player starts inside dark cave, exits to bright outside
- WASD movement, E to exit cave manually
- Third-person camera follow
- Dramatic lighting transition from cave to outside

Controls:
- WASD: Move player
- E: Exit cave (when inside)
- Mouse: No mouse control needed (keyboard only)

Run with: python mountain_cave_game.py
Requires: pip install panda3d
"""

from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from direct.gui.OnscreenText import OnscreenText
from pandacore.Vec3 import Vec3
from pandacore.Vec4 import Vec4
from pandacore.Point3 import Point3
from pandacore.NodePath import NodePath
from pandacore.PandaNode import PandaNode
from pandacore.CollisionTraverser import CollisionTraverser
from pandacore.CollisionHandlerQueue import CollisionHandlerQueue
from pandacore.CollisionSphere import CollisionSphere
from pandacore.CollisionBox import CollisionBox
from pandacore.BitMask32 import BitMask32
from direct.interval.IntervalGlobal import Sequence, Parallel, LerpPosInterval, Wait
import math


class MountainCaveGame(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)
        
        # Disable default camera control
        self.disableMouse()
        
        # Set window title
        self.setWindowTitle("PS2 Era Mountain Cave - WASD to move, E to exit cave")
        
        # Game state
        self.player_in_cave = True
        self.player_exiting = False
        self.exit_triggered = False
        
        # Setup the scene
        self.setup_lighting()
        self.create_ground()
        self.create_mountain_with_cave()
        self.create_player()
        self.setup_collision()
        self.setup_camera()
        self.setup_ui()
        self.setup_input()
        
        # Start the task loop for movement and camera follow
        self.taskMgr.add(self.update_task, "update_task")
        
        # Initial camera position (inside cave view)
        self.update_camera()
        
    def setup_lighting(self):
        """Setup dramatic lighting - dark inside cave, bright outside"""
        # Ambient light - will change based on location
        self.ambient_light = self.render.attachNewNode('ambient_light')
        self.ambient_np = self.ambient_light.attachNewNode(PandaNode("ambient"))
        # Start with cave lighting (dark, bluish)
        self.ambient_np.setLightOff()
        self.set_cave_lighting()
        
        # Directional light (sun) - only affects outside
        self.sun_light = self.render.attachNewNode('sun_light')
        self.sun_np = self.sun_light.attachNewNode(PandaNode("sun"))
        self.sun_np.setLightOff()
        self.set_outside_lighting()
        
        # Initially we're in cave lighting
        self.current_lighting = "cave"
        
    def set_cave_lighting(self):
        """Dark blue ambient light for inside cave"""
        self.ambient_np.set_color(Vec4(0.1, 0.1, 0.15, 1))  # Dark blue-grey
        self.ambient_np.set_color_scale(Vec4(0.1, 0.1, 0.15, 1))
        
    def set_outside_lighting(self):
        """Bright warm sunlight for outside"""
        self.ambient_np.set_color(Vec4(0.4, 0.35, 0.3, 1))  # Warm ambient
        self.ambient_np.set_color_scale(Vec4(0.4, 0.35, 0.3, 1))
        self.sun_np.set_color(Vec4(1.0, 0.95, 0.8, 1))  # Warm yellow sun
        self.sun_np.set_color_scale(Vec4(1.0, 0.95, 0.8, 1))
        
    def create_ground(self):
        """Create flat ground plane"""
        # Simple grey-green ground
        self.ground = self.render.attachNewNode('ground')
        
        # Create a large flat plane using polygons
        ground_size = 200
        vertices = [
            Point3(-ground_size, -ground_size, 0),
            Point3(ground_size, -ground_size, 0),
            Point3(ground_size, ground_size, 0),
            Point3(-ground_size, ground_size, 0),
        ]
        
        # Create polygon
        from pandacore.GeomVertexData import GeomVertexData
        from pandacore.GeomVertexFormat import GeomVertexFormat
        from pandacore.Geom import Geom
        from pandacore.GeomTriangles import GeomTriangles
        from pandacore.GeomVertexRewriter import GeomVertexRewriter
        from pandacore.GeomNode import GeomNode
        
        vdata = GeomVertexData('ground', GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vertex = GeomVertexRewriter(vdata, 'vertex')
        normal = GeomVertexRewriter(vdata, 'normal')
        color = GeomVertexRewriter(vdata, 'color')
        
        # Ground color - grey-green
        ground_color = Vec4(0.3, 0.35, 0.25, 1)
        ground_normal = Vec3(0, 0, 1)
        
        for v in vertices:
            vertex.addData3(v)
            normal.addData3(ground_normal)
            color.addData4(ground_color)
        
        tris = GeomTriangles(Geom.UHStatic)
        tris.addVertices(0, 1, 2)
        tris.addVertices(0, 2, 3)
        
        geom = Geom(vdata)
        geom.addPrimitive(tris)
        
        ground_node = GeomNode('ground_geom')
        ground_node.addGeom(geom)
        ground_np = self.ground.attachNewNode(ground_node)
        ground_np.setTwoSided(True)
        ground_np.setFlatShade()  # PS2 faceted look
        
        # Add collision to ground
        from pandacore.CollisionPlane import CollisionPlane
        ground_coll = self.ground.attachNewNode(CollisionPlane(Vec3(0, 0, 1), 0))
        ground_coll.node().setFromCollideMask(BitMask32.bit(0))
        ground_coll.node().setIntoCollideMask(BitMask32.bit(1))
        
    def create_mountain_with_cave(self):
        """Create low-poly mountain with visible cave entrance"""
        self.mountain = self.render.attachNewNode('mountain')
        
        # Mountain parameters
        mountain_base_radius = 40
        mountain_height = 35
        mountain_center = Point3(0, 30, 0)  # Mountain is in front of spawn
        
        # Create mountain using stacked rings of vertices (low-poly pyramid style)
        from pandacore.GeomVertexData import GeomVertexData
        from pandacore.GeomVertexFormat import GeomVertexFormat
        from pandacore.Geom import Geom
        from pandacore.GeomTriangles import GeomTriangles
        from pandacore.GeomVertexRewriter import GeomVertexRewriter
        from pandacore.GeomNode import GeomNode
        
        vdata = GeomVertexData('mountain', GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vertex = GeomVertexRewriter(vdata, 'vertex')
        normal = GeomVertexRewriter(vdata, 'normal')
        color = GeomVertexRewriter(vdata, 'color')
        
        vertices = []
        normals = []
        colors = []
        
        # Mountain color variations (brown/grey rocky look)
        rock_colors = [
            Vec4(0.45, 0.4, 0.35, 1),  # Light brown
            Vec4(0.4, 0.35, 0.3, 1),   # Medium brown
            Vec4(0.35, 0.3, 0.28, 1),  # Dark brown
            Vec4(0.5, 0.45, 0.4, 1),   # Light grey-brown
        ]
        
        # Cave entrance parameters
        cave_center_y = 30  # Center of mountain
        cave_width = 8
        cave_height = 10
        cave_depth = 15
        
        def is_in_cave_area(x, y, z):
            """Check if point is within cave entrance area"""
            # Cave is on the side facing negative Y (toward player start)
            local_y = y - cave_center_y
            if abs(x) < cave_width / 2 and local_y < 5 and local_y > -cave_depth and z < cave_height:
                return True
            return False
        
        # Build mountain in layers
        num_layers = 8
        verts_per_layer = 12  # Low poly = fewer vertices
        
        layer_vertices = []
        
        for layer in range(num_layers + 1):
            t = layer / num_layers
            radius = mountain_base_radius * (1 - t * 0.7)  # Taper toward top
            z_height = t * mountain_height
            
            layer_verts = []
            for i in range(verts_per_layer):
                angle = (2 * math.pi * i) / verts_per_layer
                x = math.cos(angle) * radius
                y = math.sin(angle) * radius + cave_center_y
                
                # Check if this vertex is near cave entrance
                in_cave = is_in_cave_area(x, y, z_height)
                
                if in_cave and layer < num_layers // 2:
                    # Skip vertices in cave area for lower layers (creates opening)
                    continue
                    
                vertex_pos = Point3(x, y, z_height)
                vertices.append(vertex_pos)
                layer_verts.append(len(vertices) - 1)
                
                # Calculate normal (pointing outward and up slightly)
                normal_vec = Vec3(x, y - cave_center_y, 0.5).normalized()
                normals.append(normal_vec)
                
                # Random rock color
                random.seed(layer * 100 + i)  # Deterministic for consistency
                col = rock_colors[random.randint(0, len(rock_colors) - 1)]
                colors.append(col)
            
            layer_vertices.append(layer_verts)
        
        # Write all vertices
        for i, v in enumerate(vertices):
            vertex.addData3(v)
            normal.addData3(normals[i])
            color.addData4(colors[i])
        
        # Create triangles connecting layers
        tris = GeomTriangles(Geom.UHStatic)
        
        for layer in range(len(layer_vertices) - 1):
            current_layer = layer_vertices[layer]
            next_layer = layer_vertices[layer + 1]
            
            for i in range(len(current_layer)):
                curr_idx = current_layer[i]
                next_idx = next_layer[i % len(next_layer)]
                next_next_idx = next_layer[(i + 1) % len(next_layer)]
                curr_next_idx = current_layer[(i + 1) % len(current_layer)]
                
                # Create two triangles per quad
                try:
                    tris.addVertices(curr_idx, next_idx, curr_next_idx)
                    tris.addVertices(curr_next_idx, next_idx, next_next_idx)
                except:
                    pass  # Skip if indices out of range
        
        # Add base of mountain
        base_z = 0
        base_verts = []
        for i in range(verts_per_layer):
            angle = (2 * math.pi * i) / verts_per_layer
            x = math.cos(angle) * mountain_base_radius
            y = math.sin(angle) * mountain_base_radius + cave_center_y
            
            # Skip cave area
            if is_in_cave_area(x, y, base_z):
                continue
                
            vertex_pos = Point3(x, y, base_z)
            vertices.append(vertex_pos)
            base_verts.append(len(vertices) - 1)
            
            vertex.addData3(vertex_pos)
            normal.addData3(Vec3(0, 0, -1))  # Downward normal for base
            color.addData4(Vec4(0.3, 0.3, 0.28, 1))  # Darker base
        
        # Connect bottom layer to base
        if layer_vertices and base_verts:
            bottom_layer = layer_vertices[0]
            for i in range(len(bottom_layer)):
                try:
                    curr = bottom_layer[i]
                    next_curr = bottom_layer[(i + 1) % len(bottom_layer)]
                    # Find corresponding base vertices
                    base_i = i % len(base_verts)
                    base_next = (i + 1) % len(base_verts)
                    
                    tris.addVertices(curr, base_verts[base_i], next_curr)
                    tris.addVertices(next_curr, base_verts[base_i], base_verts[base_next])
                except:
                    pass
        
        geom = Geom(vdata)
        geom.addPrimitive(tris)
        
        mountain_node = GeomNode('mountain_geom')
        mountain_node.addGeom(geom)
        mountain_np = self.mountain.attachNewNode(mountain_node)
        mountain_np.setTwoSided(True)
        mountain_np.setFlatShade()  # PS2 faceted look
        
        # Create cave interior tunnel
        self.create_cave_interior(cave_center_y, cave_width, cave_height, cave_depth)
        
        # Add collision to mountain (simplified as boxes)
        self.setup_mountain_collision(cave_center_y, mountain_base_radius, mountain_height)
        
    def create_cave_interior(self, center_y, width, height, depth):
        """Create the dark tunnel inside the mountain"""
        self.cave_interior = self.render.attachNewNode('cave_interior')
        
        from pandacore.GeomVertexData import GeomVertexData
        from pandacore.GeomVertexFormat import GeomVertexFormat
        from pandacore.Geom import Geom
        from pandacore.GeomTriangles import GeomTriangles
        from pandacore.GeomVertexRewriter import GeomVertexRewriter
        from pandacore.GeomNode import GeomNode
        
        vdata = GeomVertexData('cave', GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vertex = GeomVertexRewriter(vdata, 'vertex')
        normal = GeomVertexRewriter(vdata, 'normal')
        color = GeomVertexRewriter(vdata, 'color')
        
        vertices = []
        normals_list = []
        colors_list = []
        
        # Dark cave wall color
        cave_wall_color = Vec4(0.15, 0.12, 0.1, 1)  # Very dark brown
        
        # Create tunnel walls (simple box-like tunnel)
        tunnel_length = depth
        tunnel_width = width
        tunnel_height = height
        
        # Tunnel start position (at mountain surface, going inward)
        tunnel_start_y = center_y
        tunnel_end_y = center_y - tunnel_length
        
        # Create tunnel vertices
        # Back wall of cave
        back_wall_verts = []
        for dx in [-tunnel_width/2, tunnel_width/2]:
            for dz in [0, tunnel_height]:
                vertex_pos = Point3(dx, tunnel_end_y, dz)
                vertices.append(vertex_pos)
                back_wall_verts.append(len(vertices) - 1)
                normals_list.append(Vec3(0, -1, 0))
                colors_list.append(cave_wall_color)
        
        # Floor of cave
        floor_verts = []
        for dx in [-tunnel_width/2, tunnel_width/2]:
            for dy in [tunnel_start_y, tunnel_end_y]:
                vertex_pos = Point3(dx, dy, 0)
                vertices.append(vertex_pos)
                floor_verts.append(len(vertices) - 1)
                normals_list.append(Vec3(0, 0, -1))
                colors_list.append(cave_wall_color)
        
        # Ceiling of cave
        ceil_verts = []
        for dx in [-tunnel_width/2, tunnel_width/2]:
            for dy in [tunnel_start_y, tunnel_end_y]:
                vertex_pos = Point3(dx, dy, tunnel_height)
                vertices.append(vertex_pos)
                ceil_verts.append(len(vertices) - 1)
                normals_list.append(Vec3(0, 0, 1))
                colors_list.append(cave_wall_color)
        
        # Left wall
        left_wall_verts = []
        for dy in [tunnel_start_y, tunnel_end_y]:
            for dz in [0, tunnel_height]:
                vertex_pos = Point3(-tunnel_width/2, dy, dz)
                vertices.append(vertex_pos)
                left_wall_verts.append(len(vertices) - 1)
                normals_list.append(Vec3(1, 0, 0))
                colors_list.append(cave_wall_color)
        
        # Right wall
        right_wall_verts = []
        for dy in [tunnel_start_y, tunnel_end_y]:
            for dz in [0, tunnel_height]:
                vertex_pos = Point3(tunnel_width/2, dy, dz)
                vertices.append(vertex_pos)
                right_wall_verts.append(len(vertices) - 1)
                normals_list.append(Vec3(-1, 0, 0))
                colors_list.append(cave_wall_color)
        
        # Write all vertices
        for i, v in enumerate(vertices):
            vertex.addData3(v)
            normal.addData3(normals_list[i])
            color.addData4(colors_list[i])
        
        # Create triangles
        tris = GeomTriangles(Geom.UHStatic)
        
        def add_quad(v1, v2, v3, v4):
            try:
                tris.addVertices(v1, v2, v3)
                tris.addVertices(v1, v3, v4)
            except:
                pass
        
        # Back wall
        add_quad(back_wall_verts[0], back_wall_verts[1], back_wall_verts[3], back_wall_verts[2])
        
        # Floor
        add_quad(floor_verts[0], floor_verts[2], floor_verts[3], floor_verts[1])
        
        # Ceiling
        add_quad(ceil_verts[0], ceil_verts[1], ceil_verts[3], ceil_verts[2])
        
        # Left wall
        add_quad(left_wall_verts[0], left_wall_verts[2], left_wall_verts[3], left_wall_verts[1])
        
        # Right wall
        add_quad(right_wall_verts[0], right_wall_verts[1], right_wall_verts[3], right_wall_verts[2])
        
        geom = Geom(vdata)
        geom.addPrimitive(tris)
        
        cave_node = GeomNode('cave_geom')
        cave_node.addGeom(geom)
        cave_np = self.cave_interior.attachNewNode(cave_node)
        cave_np.setTwoSided(True)
        cave_np.setFlatShade()
        
        # Position cave interior correctly
        self.cave_interior.setPos(0, center_y - depth/2, 0)
        
    def setup_mountain_collision(self, center_y, base_radius, height):
        """Setup simplified collision for mountain"""
        # Use multiple collision boxes to approximate mountain shape
        collision_masks = []
        
        # Base collision box
        base_box = CollisionBox(Point3(0, center_y, height/3), base_radius, base_radius, height/3)
        base_coll = self.mountain.attachNewNode(base_box)
        base_coll.node().setIntoCollideMask(BitMask32.bit(1))
        collision_masks.append(base_coll)
        
        # Middle section
        mid_box = CollisionBox(Point3(0, center_y, height*2/3), base_radius*0.7, base_radius*0.7, height/3)
        mid_coll = self.mountain.attachNewNode(mid_box)
        mid_coll.node().setIntoCollideMask(BitMask32.bit(1))
        collision_masks.append(mid_coll)
        
        # Top section
        top_box = CollisionBox(Point3(0, center_y, height*5/6), base_radius*0.4, base_radius*0.4, height/4)
        top_coll = self.mountain.attachNewNode(top_box)
        top_coll.node().setIntoCollideMask(BitMask32.bit(1))
        collision_masks.append(top_coll)
        
        self.mountain_collision_nodes = collision_masks
        
    def create_player(self):
        """Create player as a simple colored cube/pyramid"""
        self.player = self.render.attachNewNode('player')
        
        # Player starts INSIDE the cave
        # Cave entrance is at y=30, cave goes to y=15, so start at y=20
        self.player.setPos(0, 20, 2)  # Inside cave, slightly above ground
        
        # Create player geometry (gold cube)
        from pandacore.GeomVertexData import GeomVertexData
        from pandacore.GeomVertexFormat import GeomVertexFormat
        from pandacore.Geom import Geom
        from pandacore.GeomTriangles import GeomTriangles
        from pandacore.GeomVertexRewriter import GeomVertexRewriter
        from pandacore.GeomNode import GeomNode
        
        vdata = GeomVertexData('player', GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vertex = GeomVertexRewriter(vdata, 'vertex')
        normal = GeomVertexRewriter(vdata, 'normal')
        color = GeomVertexRewriter(vdata, 'color')
        
        # Gold/red color for player
        player_color = Vec4(1.0, 0.4, 0.0, 1)  # Orange-gold
        
        # Cube vertices (size 1)
        size = 0.8
        cube_verts = [
            # Front face
            Point3(-size, -size, -size),
            Point3(size, -size, -size),
            Point3(size, size, -size),
            Point3(-size, size, -size),
            # Back face
            Point3(-size, -size, size),
            Point3(size, -size, size),
            Point3(size, size, size),
            Point3(-size, size, size),
        ]
        
        cube_normals = [
            Vec3(0, 0, -1), Vec3(0, 0, -1), Vec3(0, 0, -1), Vec3(0, 0, -1),
            Vec3(0, 0, 1), Vec3(0, 0, 1), Vec3(0, 0, 1), Vec3(0, 0, 1),
        ]
        
        for i, v in enumerate(cube_verts):
            vertex.addData3(v)
            normal.addData3(cube_normals[i])
            color.addData4(player_color)
        
        tris = GeomTriangles(Geom.UHStatic)
        # Front
        tris.addVertices(0, 1, 2)
        tris.addVertices(0, 2, 3)
        # Back
        tris.addVertices(5, 4, 7)
        tris.addVertices(5, 7, 6)
        # Left
        tris.addVertices(4, 0, 3)
        tris.addVertices(4, 3, 7)
        # Right
        tris.addVertices(1, 5, 6)
        tris.addVertices(1, 6, 2)
        # Top
        tris.addVertices(3, 2, 6)
        tris.addVertices(3, 6, 7)
        # Bottom
        tris.addVertices(0, 5, 1)
        tris.addVertices(0, 4, 5)
        
        geom = Geom(vdata)
        geom.addPrimitive(tris)
        
        player_node = GeomNode('player_geom')
        player_node.addGeom(geom)
        player_np = self.player.attachNewNode(player_node)
        player_np.setFlatShade()
        
        # Add glow effect (simple emissive color)
        player_np.setColorScale(Vec4(1.0, 0.5, 0.1, 1))
        
    def setup_collision(self):
        """Setup collision system"""
        # Collision traverser
        self.cTrav = CollisionTraverser()
        
        # Collision handler for player
        self.player_handler = CollisionHandlerQueue()
        
        # Player collision sphere
        player_radius = 1.0
        player_sphere = CollisionSphere(Point3(0, 0, 1), player_radius)
        self.player_coll = self.player.attachNewNode(player_sphere)
        self.player_coll.node().setFromCollideMask(BitMask32.bit(0))
        self.player_coll.node().setIntoCollideMask(BitMask32.bit(0))
        self.player_coll.node().setTangible(True)
        
        self.cTrav.addCollider(self.player_coll, self.player_handler)
        
    def setup_camera(self):
        """Setup third-person camera"""
        self.camera_offset = Vec3(0, -15, 8)  # Behind and above player
        self.camera_target_offset = Vec3(0, 0, 2)  # Look slightly above player center
        
    def setup_ui(self):
        """Setup on-screen text UI"""
        # Title/instructions
        self.instructions = OnscreenText(
            text="WASD: Move | E: Exit Cave",
            pos=(0, 0.95),
            scale=0.05,
            fg=(1, 1, 1, 1),
            align=OnscreenText.ACenter,
            mayChange=True
        )
        
        # Location indicator
        self.location_text = OnscreenText(
            text="Location: In Cave",
            pos=(-1.3, -0.9),
            scale=0.07,
            fg=(1, 0.3, 0.3, 1),
            align=OnscreenText.ALeft,
            mayChange=True
        )
        
        # Exit prompt (only shown in cave)
        self.exit_prompt = OnscreenText(
            text="Press E to Exit",
            pos=(0, -0.8),
            scale=0.06,
            fg=(1, 1, 0, 1),
            align=OnscreenText.ACenter,
            mayChange=True
        )
        
    def setup_input(self):
        """Setup keyboard input"""
        self.key_map = {
            'w': False,
            's': False,
            'a': False,
            'd': False,
            'e': False,
        }
        
        self.accept('w', self.set_key, ['w', True])
        self.accept('w-up', self.set_key, ['w', False])
        self.accept('s', self.set_key, ['s', True])
        self.accept('s-up', self.set_key, ['s', False])
        self.accept('a', self.set_key, ['a', True])
        self.accept('a-up', self.set_key, ['a', False])
        self.accept('d', self.set_key, ['d', True])
        self.accept('d-up', self.set_key, ['d', False])
        self.accept('e', self.trigger_exit)
        
    def set_key(self, key, value):
        """Set key state"""
        self.key_map[key] = value
        
    def trigger_exit(self):
        """Trigger exit from cave when E is pressed"""
        if self.player_in_cave and not self.exit_triggered:
            self.exit_triggered = True
            self.start_exit_sequence()
            
    def start_exit_sequence(self):
        """Start the dramatic exit sequence"""
        # Play exit animation
        self.player_exiting = True
        
        # Move player forward toward cave exit
        exit_interval = LerpPosInterval(
            self.player,
            duration=2.0,
            pos=Vec3(0, 35, 2),  # Move outside cave
            startPos=self.player.getPos()
        )
        
        # Change lighting dramatically
        def change_to_outside_lighting():
            self.sun_np.setLight(self.sun_light)
            self.current_lighting = "outside"
            self.player_in_cave = False
            self.exit_triggered = False
            self.player_exiting = False
            self.update_ui()
            
            # Sound effect placeholder (commented - would need audio file)
            # self.play_sound_effect("exit_sound")
            
        # Sequence: move then change lighting
        self.exit_seq = Sequence(
            Parallel(
                exit_interval,
            ),
            Wait(0.1),
            change_to_outside_lighting,
        )
        self.exit_seq.start()
        
    def update_ui(self):
        """Update UI text based on game state"""
        if self.player_in_cave:
            self.location_text.setText("Location: In Cave")
            self.location_text.setTextColor(1, 0.3, 0.3, 1)
            self.exit_prompt.show()
        else:
            self.location_text.setText("Location: Outside")
            self.location_text.setTextColor(0.3, 1, 0.3, 1)
            self.exit_prompt.hide()
            
    def update_task(self, task):
        """Main update loop"""
        dt = globalClock.getDt()
        
        # Handle player movement
        if not self.player_exiting:
            self.handle_movement(dt)
        
        # Update collision
        self.cTrav.traverse(self.render)
        
        # Resolve collisions
        if self.player_handler.getNumEntries() > 0:
            self.player_handler.sortEntries()
            entry = self.player_handler.getEntry(0)
            # Push player away from collision
            normal = entry.getSurfaceNormal(self.render)
            normal.z = 0  # Only horizontal push
            normal.normalize()
            push_back = normal * 0.1
            current_pos = self.player.getPos()
            self.player.setPos(current_pos + push_back)
        
        # Keep player on ground
        pos = self.player.getPos()
        if pos.z < 1:
            pos.z = 1
            self.player.setPos(pos)
        
        # Update camera
        self.update_camera()
        
        # Update UI
        self.update_ui()
        
        # Check if player walked out of cave automatically
        if self.player_in_cave and not self.exit_triggered:
            player_pos = self.player.getPos()
            # If player walks past cave exit (y > 33), trigger exit
            if player_pos.y > 33:
                self.start_exit_sequence()
        
        return Task.cont
        
    def handle_movement(self, dt):
        """Handle player movement based on input"""
        move_speed = 8.0
        
        # Get current position and heading
        pos = self.player.getPos()
        hpr = self.player.getHpr()
        
        # Calculate movement direction based on camera angle
        camera_h = self.cam.getH()
        
        # Forward/backward
        if self.key_map['w']:
            forward = Vec3(
                -math.sin(math.radians(camera_h)),
                -math.cos(math.radians(camera_h)),
                0
            ).normalized()
            pos += forward * move_speed * dt
            
        if self.key_map['s']:
            backward = Vec3(
                math.sin(math.radians(camera_h)),
                math.cos(math.radians(camera_h)),
                0
            ).normalized()
            pos += backward * move_speed * dt
            
        # Strafe left/right
        if self.key_map['a']:
            left = Vec3(
                -math.cos(math.radians(camera_h)),
                math.sin(math.radians(camera_h)),
                0
            ).normalized()
            pos += left * move_speed * dt
            
        if self.key_map['d']:
            right = Vec3(
                math.cos(math.radians(camera_h)),
                -math.sin(math.radians(camera_h)),
                0
            ).normalized()
            pos += right * move_speed * dt
            
        # Update player position
        self.player.setPos(pos)
        
        # Rotate player to face movement direction (if moving)
        if self.key_map['w'] or self.key_map['s'] or self.key_map['a'] or self.key_map['d']:
            # Face the direction of movement relative to camera
            target_h = camera_h
            if self.key_map['s']:
                target_h = (camera_h + 180) % 360
            self.player.setH(target_h)
            
    def update_camera(self):
        """Update camera to follow player in third-person"""
        player_pos = self.player.getPos()
        
        # Camera follows behind player
        camera_h = self.player.getH()
        
        # Calculate camera position behind player
        cam_distance = 15
        cam_height = 8
        
        if self.player_in_cave:
            # Closer camera in cave
            cam_distance = 8
            cam_height = 4
            
        cam_x = player_pos.x + math.sin(math.radians(camera_h)) * cam_distance
        cam_y = player_pos.y + math.cos(math.radians(camera_h)) * cam_distance
        cam_z = player_pos.z + cam_height
        
        # Smooth camera movement
        current_cam_pos = self.cam.getPos(self.render)
        target_cam_pos = Vec3(cam_x, cam_y, cam_z)
        
        # Lerp for smooth follow
        lerp_factor = 0.1
        new_cam_pos = current_cam_pos * (1 - lerp_factor) + target_cam_pos * lerp_factor
        
        self.cam.setPos(self.render, new_cam_pos)
        
        # Camera looks at player
        look_at_pos = player_pos + Vec3(0, 0, 2)
        self.cam.lookAt(self.render, look_at_pos)
        
        # Add fog for distance (PS2 style)
        if self.player_in_cave:
            # Heavy fog in cave
            self.render.setFogOff()
            # Dark ambient in cave handled by lighting
        else:
            # Distance fog outside
            fog_color = Vec4(0.7, 0.75, 0.8, 1)  # Grey-blue fog
            self.render.setFogDistance(80, 150)
            self.render.setFogColor(fog_color)


# Run the game
if __name__ == '__main__':
    game = MountainCaveGame()
    game.run()
