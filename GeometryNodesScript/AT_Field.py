import bpy
import mathutils
import os
import typing


def geometry_nodes_1_node_group(node_tree_names: dict[typing.Callable, str]):
    """Initialize Geometry Nodes node group"""
    geometry_nodes_1 = bpy.data.node_groups.new(type='GeometryNodeTree', name="Geometry Nodes")

    geometry_nodes_1.color_tag = 'NONE'
    geometry_nodes_1.description = ""
    geometry_nodes_1.default_group_node_width = 140
    geometry_nodes_1.is_modifier = True
    geometry_nodes_1.show_modifier_manage_panel = True

    # geometry_nodes_1 interface

    # Socket Geometry
    geometry_socket = geometry_nodes_1.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    geometry_socket.attribute_domain = 'POINT'
    geometry_socket.default_input = 'VALUE'
    geometry_socket.structure_type = 'AUTO'

    # Socket Geometry
    geometry_socket_1 = geometry_nodes_1.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    geometry_socket_1.attribute_domain = 'POINT'
    geometry_socket_1.default_input = 'VALUE'
    geometry_socket_1.structure_type = 'AUTO'

    # Initialize geometry_nodes_1 nodes
    
    # -------------------------------------------------------------------
    # 第一阶段：生成骨架 (Skeleton)
    # 使用 Mesh Line 生成一串点，决定了 A.T. Field 的层数 (Count)
    # -------------------------------------------------------------------
    # Node Mesh Line
    group_output = geometry_nodes_1.nodes.new("NodeGroupOutput")
    group_output.name = "Group Output"
    group_output.is_active_output = True

    # Node Mesh Line
    mesh_line = geometry_nodes_1.nodes.new("GeometryNodeMeshLine")
    mesh_line.name = "Mesh Line"
    mesh_line.count_mode = 'TOTAL'
    mesh_line.mode = 'OFFSET'
    # Count
    # 这里的 8 代表防御屏障的层数。修改此值可以增加或减少层数。
    mesh_line.inputs[0].default_value = 8
    # Start Location
    mesh_line.inputs[2].default_value = (0.0, 0.0, 0.0)
    # Offset
    mesh_line.inputs[3].default_value = (0.0, 0.0, 0.0)

    # -------------------------------------------------------------------
    # 第二阶段：定义形状 (Soul)
    # A.T. Field 的核心是一个八边形。
    # 关键挑战：试着把下面的 default_value 改成 3，你会得到一个三角形的立场！
    # -------------------------------------------------------------------
    # Node Mesh Circle
    mesh_circle = geometry_nodes_1.nodes.new("GeometryNodeMeshCircle")
    mesh_circle.name = "Mesh Circle"
    mesh_circle.fill_type = 'NGON'
    # Vertices
    # 必须是 8！这是庵野秀明的浪漫。
    mesh_circle.inputs[0].default_value = 8
    # Radius
    mesh_circle.inputs[1].default_value = 1.0

    # -------------------------------------------------------------------
    # 第三阶段：实例化 (Instantiation)
    # 将八边形“灵魂”安放到骨架的每一个点上。
    # -------------------------------------------------------------------
    # Node Instance on Points
    instance_on_points = geometry_nodes_1.nodes.new("GeometryNodeInstanceOnPoints")
    instance_on_points.name = "Instance on Points"
    # Selection
    instance_on_points.inputs[1].default_value = True
    # Pick Instance
    instance_on_points.inputs[3].default_value = False
    # Instance Index
    instance_on_points.inputs[4].default_value = 0
    # Rotation
    instance_on_points.inputs[5].default_value = (0.0, 0.0, 0.0)
    # Scale
    instance_on_points.inputs[6].default_value = (1.0, 1.0, 1.0)

    # -------------------------------------------------------------------
    # 第四阶段：让它扩散 (Diffusion)
    # 利用 Index (索引) 控制每一层的大小，形成线性增长的同心结构。
    # 几何节点本质上就是并行的 For 循环：for i in range(8): scale = i * 0.4
    # -------------------------------------------------------------------
    # Node Index
    index = geometry_nodes_1.nodes.new("GeometryNodeInputIndex")
    index.name = "Index"

    # Node Math
    # 控制扩散的间距，防止层与层之间隔得太远。
    math = geometry_nodes_1.nodes.new("ShaderNodeMath")
    math.name = "Math"
    math.operation = 'MULTIPLY'
    math.use_clamp = False
    # Value_001
    math.inputs[1].default_value = 0.4000000059604645

    # Node Scale Instances
    # 执行缩放：索引越大的点，生成的八边形越大。
    scale_instances = geometry_nodes_1.nodes.new("GeometryNodeScaleInstances")
    scale_instances.name = "Scale Instances"
    # Selection
    scale_instances.inputs[1].default_value = True
    # Center
    scale_instances.inputs[3].default_value = (0.0, 0.0, 0.0)
    # Local Space
    scale_instances.inputs[4].default_value = True

    # -------------------------------------------------------------------
    # 第五阶段：分离边框 (Border)
    # 制作发光的实体边缘管线，与中间的玻璃面区分开。
    # 流向A：Scale Instances -> Realize Instances -> Set Material (AT_Glass) -> Join Geometry
    # 流向B：Scale Instances -> Realize Instances -> Mesh to Curve -> Curve to Mesh -> Set Material (AT_Glow) -> Join Geometry
    # -------------------------------------------------------------------
    # Node Realize Instances
    realize_instances = geometry_nodes_1.nodes.new("GeometryNodeRealizeInstances")
    realize_instances.name = "Realize Instances"
    # Selection
    realize_instances.inputs[1].default_value = True
    # Realize All
    realize_instances.inputs[2].default_value = True
    # Depth
    realize_instances.inputs[3].default_value = 0

    # Node Curve to Mesh
    # 将边框曲线变成有厚度的实体管子
    curve_to_mesh = geometry_nodes_1.nodes.new("GeometryNodeCurveToMesh")
    curve_to_mesh.name = "Curve to Mesh"
    # Scale
    curve_to_mesh.inputs[2].default_value = 1.0
    # Fill Caps
    curve_to_mesh.inputs[3].default_value = False

    # Node Curve Circle
    # 这里的 Profile Curve 决定了边框管子的截面形状和粗细
    curve_circle = geometry_nodes_1.nodes.new("GeometryNodeCurvePrimitiveCircle")
    curve_circle.name = "Curve Circle"
    curve_circle.mode = 'RADIUS'
    # Resolution
    curve_circle.inputs[0].default_value = 32
    # Radius
    curve_circle.inputs[4].default_value = 0.019999999552965164

    # Node Mesh to Curve
    # 提取八边形的边缘
    mesh_to_curve = geometry_nodes_1.nodes.new("GeometryNodeMeshToCurve")
    mesh_to_curve.name = "Mesh to Curve"
    mesh_to_curve.mode = 'EDGES'
    # Selection
    mesh_to_curve.inputs[1].default_value = True

    # Node Join Geometry
    # 最终合并：玻璃面 + 发光边框
    join_geometry = geometry_nodes_1.nodes.new("GeometryNodeJoinGeometry")
    join_geometry.name = "Join Geometry"

    # Node Set Material
    # 赋予中间面玻璃材质 (AT_Glass)
    set_material = geometry_nodes_1.nodes.new("GeometryNodeSetMaterial")
    set_material.name = "Set Material"
    # Selection
    set_material.inputs[1].default_value = True
    if "AT_Glass" in bpy.data.materials:
        set_material.inputs[2].default_value = bpy.data.materials["AT_Glass"]

    # Node Set Material.001
    # 赋予边框发光材质 (AT_Glow)
    set_material_001 = geometry_nodes_1.nodes.new("GeometryNodeSetMaterial")
    set_material_001.name = "Set Material.001"
    # Selection
    set_material_001.inputs[1].default_value = True
    if "AT_Glow" in bpy.data.materials:
        set_material_001.inputs[2].default_value = bpy.data.materials["AT_Glow"]

    # Set locations
    geometry_nodes_1.nodes["Group Output"].location = (1426.7659912109375, -90.0030746459961)
    geometry_nodes_1.nodes["Mesh Line"].location = (-430.81005859375, 203.0310516357422)
    geometry_nodes_1.nodes["Mesh Circle"].location = (-423.93603515625, -139.5669403076172)
    geometry_nodes_1.nodes["Instance on Points"].location = (-141.23919677734375, 98.6208267211914)
    geometry_nodes_1.nodes["Index"].location = (-418.8713073730469, -357.8580017089844)
    geometry_nodes_1.nodes["Math"].location = (-159.2653045654297, -301.95233154296875)
    geometry_nodes_1.nodes["Scale Instances"].location = (234.87953186035156, 103.79102325439453)
    geometry_nodes_1.nodes["Realize Instances"].location = (448.091064453125, -144.917724609375)
    geometry_nodes_1.nodes["Curve to Mesh"].location = (835.4308471679688, -233.02850341796875)
    geometry_nodes_1.nodes["Curve Circle"].location = (399.8099670410156, -346.939697265625)
    geometry_nodes_1.nodes["Mesh to Curve"].location = (643.6690063476562, -104.2864761352539)
    geometry_nodes_1.nodes["Join Geometry"].location = (1225.33544921875, -74.42056274414062)
    geometry_nodes_1.nodes["Set Material"].location = (606.4746704101562, 67.48619079589844)
    geometry_nodes_1.nodes["Set Material.001"].location = (1045.18212890625, -183.3514862060547)

    # Set dimensions
    geometry_nodes_1.nodes["Group Output"].width  = 140.0
    geometry_nodes_1.nodes["Group Output"].height = 100.0

    geometry_nodes_1.nodes["Mesh Line"].width  = 140.0
    geometry_nodes_1.nodes["Mesh Line"].height = 100.0

    geometry_nodes_1.nodes["Mesh Circle"].width  = 140.0
    geometry_nodes_1.nodes["Mesh Circle"].height = 100.0

    geometry_nodes_1.nodes["Instance on Points"].width  = 140.0
    geometry_nodes_1.nodes["Instance on Points"].height = 100.0

    geometry_nodes_1.nodes["Index"].width  = 140.0
    geometry_nodes_1.nodes["Index"].height = 100.0

    geometry_nodes_1.nodes["Math"].width  = 140.0
    geometry_nodes_1.nodes["Math"].height = 100.0

    geometry_nodes_1.nodes["Scale Instances"].width  = 140.0
    geometry_nodes_1.nodes["Scale Instances"].height = 100.0

    geometry_nodes_1.nodes["Realize Instances"].width  = 140.0
    geometry_nodes_1.nodes["Realize Instances"].height = 100.0

    geometry_nodes_1.nodes["Curve to Mesh"].width  = 140.0
    geometry_nodes_1.nodes["Curve to Mesh"].height = 100.0

    geometry_nodes_1.nodes["Curve Circle"].width  = 140.0
    geometry_nodes_1.nodes["Curve Circle"].height = 100.0

    geometry_nodes_1.nodes["Mesh to Curve"].width  = 140.0
    geometry_nodes_1.nodes["Mesh to Curve"].height = 100.0

    geometry_nodes_1.nodes["Join Geometry"].width  = 140.0
    geometry_nodes_1.nodes["Join Geometry"].height = 100.0

    geometry_nodes_1.nodes["Set Material"].width  = 140.0
    geometry_nodes_1.nodes["Set Material"].height = 100.0

    geometry_nodes_1.nodes["Set Material.001"].width  = 140.0
    geometry_nodes_1.nodes["Set Material.001"].height = 100.0


    # Initialize geometry_nodes_1 links

    # mesh_line.Mesh -> instance_on_points.Points
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Mesh Line"].outputs[0],
        geometry_nodes_1.nodes["Instance on Points"].inputs[0]
    )
    # mesh_circle.Mesh -> instance_on_points.Instance
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Mesh Circle"].outputs[0],
        geometry_nodes_1.nodes["Instance on Points"].inputs[2]
    )
    # index.Index -> math.Value
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Index"].outputs[0],
        geometry_nodes_1.nodes["Math"].inputs[0]
    )
    # math.Value -> scale_instances.Scale
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Math"].outputs[0],
        geometry_nodes_1.nodes["Scale Instances"].inputs[2]
    )
    # instance_on_points.Instances -> scale_instances.Instances
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Instance on Points"].outputs[0],
        geometry_nodes_1.nodes["Scale Instances"].inputs[0]
    )
    # scale_instances.Instances -> realize_instances.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Scale Instances"].outputs[0],
        geometry_nodes_1.nodes["Realize Instances"].inputs[0]
    )
    # realize_instances.Geometry -> mesh_to_curve.Mesh
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Realize Instances"].outputs[0],
        geometry_nodes_1.nodes["Mesh to Curve"].inputs[0]
    )
    # mesh_to_curve.Curve -> curve_to_mesh.Curve
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Mesh to Curve"].outputs[0],
        geometry_nodes_1.nodes["Curve to Mesh"].inputs[0]
    )
    # curve_circle.Curve -> curve_to_mesh.Profile Curve
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Curve Circle"].outputs[0],
        geometry_nodes_1.nodes["Curve to Mesh"].inputs[1]
    )
    # join_geometry.Geometry -> group_output.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Join Geometry"].outputs[0],
        geometry_nodes_1.nodes["Group Output"].inputs[0]
    )
    # set_material_001.Geometry -> join_geometry.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Set Material.001"].outputs[0],
        geometry_nodes_1.nodes["Join Geometry"].inputs[0]
    )
    # scale_instances.Instances -> set_material.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Scale Instances"].outputs[0],
        geometry_nodes_1.nodes["Set Material"].inputs[0]
    )
    # curve_to_mesh.Mesh -> set_material_001.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Curve to Mesh"].outputs[0],
        geometry_nodes_1.nodes["Set Material.001"].inputs[0]
    )
    # set_material.Geometry -> join_geometry.Geometry
    geometry_nodes_1.links.new(
        geometry_nodes_1.nodes["Set Material"].outputs[0],
        geometry_nodes_1.nodes["Join Geometry"].inputs[0]
    )

    return geometry_nodes_1


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names : dict[typing.Callable, str] = {}

    geometry_nodes = geometry_nodes_1_node_group(node_tree_names)
    node_tree_names[geometry_nodes_1_node_group] = geometry_nodes.name

