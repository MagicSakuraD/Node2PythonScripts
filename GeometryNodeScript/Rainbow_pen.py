import bpy  # Blender Python API
import mathutils  # Blender 数学工具库
import os  # 操作系统接口
import typing  # 类型提示


def geometry_nodes_002_1_node_group(node_tree_names: dict[typing.Callable, str]):
    """初始化几何节点组（Geometry Nodes.002）"""
    geometry_nodes_002_1 = bpy.data.node_groups.new(type='GeometryNodeTree', name="Geometry Nodes.002")

    # 设置节点组属性
    geometry_nodes_002_1.color_tag = 'NONE'
    geometry_nodes_002_1.description = ""
    geometry_nodes_002_1.default_group_node_width = 140
    geometry_nodes_002_1.is_modifier = True
    geometry_nodes_002_1.show_modifier_manage_panel = True

    # 配置几何节点组接口

    # 输出接口：几何数据
    geometry_socket = geometry_nodes_002_1.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    geometry_socket.attribute_domain = 'POINT'
    geometry_socket.default_input = 'VALUE'
    geometry_socket.structure_type = 'AUTO'

    # 输出接口：几何数据（副本）
    geometry_socket_1 = geometry_nodes_002_1.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    geometry_socket_1.attribute_domain = 'POINT'
    geometry_socket_1.default_input = 'VALUE'
    geometry_socket_1.structure_type = 'AUTO'

    # 输入接口：几何数据
    geometry_socket_2 = geometry_nodes_002_1.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    geometry_socket_2.attribute_domain = 'POINT'
    geometry_socket_2.default_input = 'VALUE'
    geometry_socket_2.structure_type = 'AUTO'

    # 初始化节点

    # 群组输入节点
    group_input = geometry_nodes_002_1.nodes.new("NodeGroupInput")
    group_input.name = "Group Input"

    # 颜色渐变节点（用于彩虹笔效果）
    color_ramp = geometry_nodes_002_1.nodes.new("ShaderNodeValToRGB")
    color_ramp.name = "Color Ramp"
    color_ramp.color_ramp.color_mode = 'HSV'  # 使用 HSV 色彩空间实现彩虹效果
    color_ramp.color_ramp.hue_interpolation = 'CW'  # 顺时针插值
    color_ramp.color_ramp.interpolation = 'LINEAR'

    # 初始化颜色渐变的关键点（从红到紫的彩虹色）
    color_ramp.color_ramp.elements.remove(color_ramp.color_ramp.elements[0])
    color_ramp_cre_0 = color_ramp.color_ramp.elements[0]
    color_ramp_cre_0.position = 0.0
    color_ramp_cre_0.alpha = 1.0
    color_ramp_cre_0.color = (0.8631573915481567, 0.05780543386936188, 0.05780543386936188, 1.0)  # 红色

    color_ramp_cre_1 = color_ramp.color_ramp.elements.new(0.20643937587738037)
    color_ramp_cre_1.alpha = 1.0
    color_ramp_cre_1.color = (0.9052319526672363, 0.1146233081817627, 0.03291431441903114, 1.0)  # 橙色

    color_ramp_cre_2 = color_ramp.color_ramp.elements.new(0.36037009954452515)
    color_ramp_cre_2.alpha = 1.0
    color_ramp_cre_2.color = (0.8227860927581787, 0.45078593492507935, 0.002428215928375721, 1.0)  # 黄色

    color_ramp_cre_3 = color_ramp.color_ramp.elements.new(0.5125346779823303)
    color_ramp_cre_3.alpha = 1.0
    color_ramp_cre_3.color = (0.01599629782140255, 0.5583406090736389, 0.1119324341416359, 1.0)  # 绿色

    color_ramp_cre_4 = color_ramp.color_ramp.elements.new(0.6675982475280762)
    color_ramp_cre_4.alpha = 1.0
    color_ramp_cre_4.color = (0.006995411589741707, 0.479320228099823, 0.3813261389732361, 1.0)  # 青色

    color_ramp_cre_5 = color_ramp.color_ramp.elements.new(0.8343361020088196)
    color_ramp_cre_5.alpha = 1.0
    color_ramp_cre_5.color = (0.043735045939683914, 0.22322800755500793, 0.9215819835662842, 1.0)  # 蓝色

    color_ramp_cre_6 = color_ramp.color_ramp.elements.new(0.9215621948242188)
    color_ramp_cre_6.alpha = 1.0
    color_ramp_cre_6.color = (0.25818297266960144, 0.10702312737703323, 0.9215819835662842, 1.0)  # 靛色

    color_ramp_cre_7 = color_ramp.color_ramp.elements.new(1.0)
    color_ramp_cre_7.alpha = 1.0
    color_ramp_cre_7.color = (0.3915725648403168, 0.09084172546863556, 0.9301111102104187, 1.0)  # 紫色


    # 设置笔画颜色节点
    set_grease_pencil_color = geometry_nodes_002_1.nodes.new("GeometryNodeSetGreasePencilColor")
    set_grease_pencil_color.name = "Set Grease Pencil Color"
    set_grease_pencil_color.mode = 'STROKE'
    # 选择范围：全部笔画
    set_grease_pencil_color.inputs[1].default_value = True
    # 不透明度
    set_grease_pencil_color.inputs[3].default_value = 1.0

    # 复制元素节点（在曲线上复制多个分支）
    duplicate_elements = geometry_nodes_002_1.nodes.new("GeometryNodeDuplicateElements")
    duplicate_elements.name = "Duplicate Elements"
    duplicate_elements.domain = 'SPLINE'
    # 选择范围：全部样条线
    duplicate_elements.inputs[1].default_value = True
    # 数量：复制 7 份
    duplicate_elements.inputs[2].default_value = 7

    # 数学节点：除法（用于计算颜色渐变系数）
    math = geometry_nodes_002_1.nodes.new("ShaderNodeMath")
    math.name = "Math"
    math.operation = 'DIVIDE'
    math.use_clamp = False
    # 除数：6.0
    math.inputs[1].default_value = 6.0

    # 数学节点.001：减法（计算偏移因子）
    math_001 = geometry_nodes_002_1.nodes.new("ShaderNodeMath")
    math_001.name = "Math.001"
    math_001.operation = 'SUBTRACT'
    math_001.use_clamp = False
    # 被减数：0.5
    math_001.inputs[0].default_value = 0.5

    # 数学节点.002：乘法（最终缩放计算）
    math_002 = geometry_nodes_002_1.nodes.new("ShaderNodeMath")
    math_002.name = "Math.002"
    math_002.operation = 'MULTIPLY'
    math_002.use_clamp = False
    # 乘数：0.0
    math_002.inputs[1].default_value = 0.0

    # 向量数学节点（计算偏移向量）
    vector_math = geometry_nodes_002_1.nodes.new("ShaderNodeVectorMath")
    vector_math.name = "Vector Math"
    vector_math.operation = 'SCALE'

    # 设置曲线法线节点（设置笔画方向）
    set_curve_normal = geometry_nodes_002_1.nodes.new("GeometryNodeSetCurveNormal")
    set_curve_normal.name = "Set Curve Normal"
    # 选择范围：全部曲线
    set_curve_normal.inputs[1].default_value = True
    # 模式：Z 轴向上
    set_curve_normal.inputs[2].default_value = 'Z Up'
    # 法线向量
    set_curve_normal.inputs[3].default_value = (0.0, 1.0, 0.0)

    # 设置位置节点（控制笔画偏移）
    set_position = geometry_nodes_002_1.nodes.new("GeometryNodeSetPosition")
    set_position.name = "Set Position"
    # 选择范围：全部
    set_position.inputs[1].default_value = True
    # 位置偏移：默认无偏移
    set_position.inputs[2].default_value = (0.0, 0.0, 0.0)

    # 法线输入节点（获取表面法线）
    normal = geometry_nodes_002_1.nodes.new("GeometryNodeInputNormal")
    normal.name = "Normal"
    normal.legacy_corner_normals = False

    # 群组输出节点
    group_output = geometry_nodes_002_1.nodes.new("NodeGroupOutput")
    group_output.name = "Group Output"
    group_output.is_active_output = True

    # 设置节点位置（调整节点在编辑器中的显示位置）
    geometry_nodes_002_1.nodes["Group Input"].location = (-846.8740234375, -474.3875427246094)
    geometry_nodes_002_1.nodes["Color Ramp"].location = (333.7973327636719, -812.7415161132812)
    geometry_nodes_002_1.nodes["Set Grease Pencil Color"].location = (1259.8333740234375, -567.1832885742188)
    geometry_nodes_002_1.nodes["Duplicate Elements"].location = (-367.1228942871094, -484.1742858886719)
    geometry_nodes_002_1.nodes["Math"].location = (-143.41087341308594, -666.5883178710938)
    geometry_nodes_002_1.nodes["Math.001"].location = (-59.0893669128418, -494.7277526855469)
    geometry_nodes_002_1.nodes["Math.002"].location = (176.6644744873047, -500.7533874511719)
    geometry_nodes_002_1.nodes["Vector Math"].location = (661.19775390625, -647.6113891601562)
    geometry_nodes_002_1.nodes["Set Curve Normal"].location = (-565.1024780273438, -494.1439208984375)
    geometry_nodes_002_1.nodes["Set Position"].location = (856.95458984375, -340.7471008300781)
    geometry_nodes_002_1.nodes["Normal"].location = (403.5240173339844, -472.2175598144531)
    geometry_nodes_002_1.nodes["Group Output"].location = (1608.85107421875, -627.9091186523438)

    # 设置节点尺寸
    geometry_nodes_002_1.nodes["Group Input"].width  = 140.0
    geometry_nodes_002_1.nodes["Group Input"].height = 100.0

    geometry_nodes_002_1.nodes["Color Ramp"].width  = 700.0
    geometry_nodes_002_1.nodes["Color Ramp"].height = 100.0

    geometry_nodes_002_1.nodes["Set Grease Pencil Color"].width  = 170.0
    geometry_nodes_002_1.nodes["Set Grease Pencil Color"].height = 100.0

    geometry_nodes_002_1.nodes["Duplicate Elements"].width  = 140.0
    geometry_nodes_002_1.nodes["Duplicate Elements"].height = 100.0

    geometry_nodes_002_1.nodes["Math"].width  = 140.0
    geometry_nodes_002_1.nodes["Math"].height = 100.0

    geometry_nodes_002_1.nodes["Math.001"].width  = 140.0
    geometry_nodes_002_1.nodes["Math.001"].height = 100.0

    geometry_nodes_002_1.nodes["Math.002"].width  = 140.0
    geometry_nodes_002_1.nodes["Math.002"].height = 100.0

    geometry_nodes_002_1.nodes["Vector Math"].width  = 140.0
    geometry_nodes_002_1.nodes["Vector Math"].height = 100.0

    geometry_nodes_002_1.nodes["Set Curve Normal"].width  = 140.0
    geometry_nodes_002_1.nodes["Set Curve Normal"].height = 100.0

    geometry_nodes_002_1.nodes["Set Position"].width  = 140.0
    geometry_nodes_002_1.nodes["Set Position"].height = 100.0

    geometry_nodes_002_1.nodes["Normal"].width  = 140.0
    geometry_nodes_002_1.nodes["Normal"].height = 100.0

    geometry_nodes_002_1.nodes["Group Output"].width  = 140.0
    geometry_nodes_002_1.nodes["Group Output"].height = 100.0


    # 初始化节点连接（建立数据流）

    # 颜色渐变的颜色输出 -> 笔画颜色节点
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Color Ramp"].outputs[0],
        geometry_nodes_002_1.nodes["Set Grease Pencil Color"].inputs[2]
    )
    # 减法结果 -> 乘法节点第一个输入
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Math.001"].outputs[0],
        geometry_nodes_002_1.nodes["Math.002"].inputs[0]
    )
    # 乘法结果 -> 向量缩放因子
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Math.002"].outputs[0],
        geometry_nodes_002_1.nodes["Vector Math"].inputs[3]
    )
    # 向量缩放结果 -> 位置偏移
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Vector Math"].outputs[0],
        geometry_nodes_002_1.nodes["Set Position"].inputs[3]
    )
    # 曲线法线输出 -> 复制元素的输入
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Set Curve Normal"].outputs[0],
        geometry_nodes_002_1.nodes["Duplicate Elements"].inputs[0]
    )
    # 表面法线 -> 向量缩放向量
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Normal"].outputs[0],
        geometry_nodes_002_1.nodes["Vector Math"].inputs[0]
    )
    # 输入几何 -> 曲线法线设置
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Group Input"].outputs[0],
        geometry_nodes_002_1.nodes["Set Curve Normal"].inputs[0]
    )
    # 除法结果（颜色系数）-> 颜色渐变因子
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Math"].outputs[0],
        geometry_nodes_002_1.nodes["Color Ramp"].inputs[0]
    )
    # 复制索引 -> 除法节点（用于计算颜色）
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Duplicate Elements"].outputs[1],
        geometry_nodes_002_1.nodes["Math"].inputs[0]
    )
    # 笔画颜色输出 -> 群组输出
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Set Grease Pencil Color"].outputs[0],
        geometry_nodes_002_1.nodes["Group Output"].inputs[0]
    )
    # 复制索引 -> 减法节点（用于计算偏移）
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Duplicate Elements"].outputs[1],
        geometry_nodes_002_1.nodes["Math.001"].inputs[1]
    )
    # 复制的几何 -> 位置设置
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Duplicate Elements"].outputs[0],
        geometry_nodes_002_1.nodes["Set Position"].inputs[0]
    )
    # 位置设置输出 -> 笔画颜色
    geometry_nodes_002_1.links.new(
        geometry_nodes_002_1.nodes["Set Position"].outputs[0],
        geometry_nodes_002_1.nodes["Set Grease Pencil Color"].inputs[0]
    )

    return geometry_nodes_002_1


if __name__ == "__main__":
    # 存储节点树创建函数和对应的节点树名称映射
    # 这样可以避免重复创建相同的节点树
    node_tree_names : dict[typing.Callable, str] = {}

    # 创建几何节点组
    geometry_nodes_002 = geometry_nodes_002_1_node_group(node_tree_names)
    # 记录节点树名称映射
    node_tree_names[geometry_nodes_002_1_node_group] = geometry_nodes_002.name

