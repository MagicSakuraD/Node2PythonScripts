import bpy
import mathutils
import os
import typing


def neon_edge_detect_1_node_group(node_tree_names: dict[typing.Callable, str]):
    """
    霓虹边缘检测 (Neon Edge Detect) - 赛博朋克风格的边缘发光效果
    
    这是做赛博朋克风格或者全息投影效果常用的技术。
    你要是把这个逻辑搞懂了，以后做UI特效也不用求人了。
    
    【核心原理】
    这个效果的核心在于并不直接处理原图，而是制造一个原图的"变体"，
    然后通过数学运算（差值）提取特征。
    
    公式：Final = Original + (Dilated - Eroded)
    
    【技术路线】
    1. 准备节点：使用 Render Layers 的 Alpha 通道作为遮罩
    2. 扩张 (Dilate)：将边缘向外扩展
    3. 收缩 (Erode)：将边缘向内收缩
    4. 互相抵消 (Difference)：提取边缘轮廓
    5. 注入灵魂 (Glare)：添加发光效果
    6. 合并：将发光边缘叠回原图
    
    【应用场景】
    - 赛博朋克风格渲染
    - 全息投影效果
    - UI 特效（按钮高亮、边框发光等）
    - 科幻风格后期处理
    """
    neon_edge_detect_1 = bpy.data.node_groups.new(type='CompositorNodeTree', name="Neon Edge Detect")

    neon_edge_detect_1.color_tag = 'NONE'
    neon_edge_detect_1.description = ""
    neon_edge_detect_1.default_group_node_width = 140
    # neon_edge_detect_1 interface

    # Socket Image
    image_socket = neon_edge_detect_1.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    image_socket.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket.attribute_domain = 'POINT'
    image_socket.default_input = 'VALUE'
    image_socket.structure_type = 'AUTO'

    # Socket Image
    image_socket_1 = neon_edge_detect_1.interface.new_socket(name="Image", in_out='INPUT', socket_type='NodeSocketColor')
    image_socket_1.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket_1.attribute_domain = 'POINT'
    image_socket_1.default_input = 'VALUE'
    image_socket_1.structure_type = 'AUTO'

    # Initialize neon_edge_detect_1 nodes

    # Node Group Output
    group_output = neon_edge_detect_1.nodes.new("NodeGroupOutput")
    group_output.name = "Group Output"
    group_output.is_active_output = True

    # -------------------------------------------------------------------
    # 第一阶段：准备节点
    # 你需要一个黑白遮罩或者 Render Layers 中的 Alpha 通道
    # Alpha 通道包含了物体的轮廓信息，这是边缘检测的基础
    # -------------------------------------------------------------------
    # Node Render Layers
    render_layers = neon_edge_detect_1.nodes.new("CompositorNodeRLayers")
    render_layers.name = "Render Layers"
    render_layers.layer = 'ViewLayer'

    # Node Reroute
    # 用于将最终结果同时输出到 Group Output 和 Viewer
    reroute = neon_edge_detect_1.nodes.new("NodeReroute")
    reroute.name = "Reroute"
    reroute.socket_idname = "NodeSocketColor"
    # Node Viewer
    # 用于在编辑器中预览霓虹边缘效果
    viewer = neon_edge_detect_1.nodes.new("CompositorNodeViewer")
    viewer.name = "Viewer"
    viewer.ui_shortcut = 0

    # -------------------------------------------------------------------
    # 第二阶段：扩张 (Dilate)
    # 将边缘向外扩展，这是制造"变体"的第一步
    # 扩张后的图像会比原图更大，边缘更粗
    # -------------------------------------------------------------------
    # Node Dilate/Erode
    dilate_erode = neon_edge_detect_1.nodes.new("CompositorNodeDilateErode")
    dilate_erode.name = "Dilate/Erode"
    # Size（扩张距离）
    # 正数表示扩张，比如 2 或 7
    # 值越大，边缘越粗，最终发光效果越明显
    dilate_erode.inputs[1].default_value = 7
    # Type（类型）
    # Distance：基于距离的扩张，效果更平滑自然
    dilate_erode.inputs[2].default_value = 'Distance'
    # Falloff Size（衰减大小）
    dilate_erode.inputs[3].default_value = 0.0
    # Falloff（衰减类型）
    # Smooth：平滑衰减，边缘过渡更自然
    dilate_erode.inputs[4].default_value = 'Smooth'

    # -------------------------------------------------------------------
    # 第三阶段：收缩 (Erode)
    # 将边缘向内收缩，这是制造"变体"的第二步
    # 收缩后的图像会比原图更小，边缘更细
    # -------------------------------------------------------------------
    # Node Dilate/Erode.001
    dilate_erode_001 = neon_edge_detect_1.nodes.new("CompositorNodeDilateErode")
    dilate_erode_001.name = "Dilate/Erode.001"
    # Size（收缩距离）
    # 负数表示收缩，比如 -2 或 -8
    # 绝对值越大，收缩越多，最终边缘线越细
    # 设为 0 可以得到更宽的边缘
    dilate_erode_001.inputs[1].default_value = -8
    # Type（类型）
    dilate_erode_001.inputs[2].default_value = 'Distance'
    # Falloff Size
    dilate_erode_001.inputs[3].default_value = 0.0
    # Falloff
    dilate_erode_001.inputs[4].default_value = 'Smooth'

    # -------------------------------------------------------------------
    # 第四阶段：互相抵消 (Difference)
    # 这是整个效果的核心：通过差值运算提取边缘轮廓
    # 扩张的图像 - 收缩的图像 = 边缘轮廓线
    # 现在的图像：原本的物体被挖空了，只剩下边缘的轮廓线
    # -------------------------------------------------------------------
    # Node Mix
    mix = neon_edge_detect_1.nodes.new("ShaderNodeMix")
    mix.name = "Mix"
    mix.blend_type = 'DIFFERENCE'  # 差值模式：|A - B|
    mix.clamp_factor = True
    mix.clamp_result = False
    mix.data_type = 'RGBA'
    mix.factor_mode = 'UNIFORM'
    # Factor_Float（混合因子）
    # 控制差值的强度，0.5 表示中等强度
    mix.inputs[0].default_value = 0.5

    # -------------------------------------------------------------------
    # 第五阶段：注入灵魂 (Glow)
    # 给提取出来的轮廓线添加发光效果，这是"霓虹"效果的关键
    # 可以使用 Glare（眩光）节点或 Blur 节点来实现
    # -------------------------------------------------------------------
    # Node Glare
    glare = neon_edge_detect_1.nodes.new("CompositorNodeGlare")
    glare.name = "Glare"
    # Type（眩光类型）
    # Fog Glow：雾状发光，适合霓虹边缘效果
    glare.inputs[1].default_value = 'Fog Glow'
    # Quality（质量）
    # Medium：中等质量，平衡效果和性能
    glare.inputs[2].default_value = 'Medium'
    # Highlights Threshold（高光阈值）
    # 控制哪些区域会被视为高光
    glare.inputs[3].default_value = 1.0
    # Highlights Smoothness（高光平滑度）
    glare.inputs[4].default_value = 0.10000000149011612
    # Clamp Highlights（限制高光）
    glare.inputs[5].default_value = False
    # Maximum Highlights（最大高光数）
    glare.inputs[6].default_value = 10.0
    # Strength（强度）
    # 控制发光的强度，这是最关键的参数之一
    glare.inputs[7].default_value = 0.6022099256515503
    # Saturation（饱和度）
    # 控制发光颜色的饱和度
    glare.inputs[8].default_value = 0.7569060921669006
    # Tint（色调）
    # 设置发光的颜色，这里是一个偏红的色调（适合赛博朋克风格）
    glare.inputs[9].default_value = (1.0, 0.14772027730941772, 0.19319814443588257, 1.0)
    # Size（大小）
    # 控制发光范围的大小
    glare.inputs[10].default_value = 0.5883978009223938
    # Streaks（条纹数）
    glare.inputs[11].default_value = 4
    # Streaks Angle（条纹角度）
    glare.inputs[12].default_value = 0.0
    # Iterations（迭代次数）
    # 控制效果的精细程度
    glare.inputs[13].default_value = 3
    # Fade（衰减）
    glare.inputs[14].default_value = 0.8999999761581421
    # Color Modulation（颜色调制）
    glare.inputs[15].default_value = 0.25
    # Diagonal Star（对角星形）
    glare.inputs[16].default_value = True
    # Sun Position（太阳位置）
    glare.inputs[17].default_value = (0.5, 0.5)
    # Jitter（抖动）
    glare.inputs[18].default_value = 0.0
    # Kernel Data Type（核心数据类型）
    glare.inputs[19].default_value = 'Float'
    # Float Kernel
    glare.inputs[20].default_value = 0.0
    # Color Kernel（颜色核心）
    glare.inputs[21].default_value = (0.800000011920929, 0.800000011920929, 0.800000011920929, 1.0)

    # -------------------------------------------------------------------
    # 第六阶段：合并
    # 用 Mix (Add/Screen) 把这个发光的边缘叠回原图
    # 这是最终效果的合成步骤
    # -------------------------------------------------------------------
    # Node Mix.001
    mix_001 = neon_edge_detect_1.nodes.new("ShaderNodeMix")
    mix_001.name = "Mix.001"
    mix_001.blend_type = 'MIX'  # 也可以使用 'ADD'（相加）或 'SCREEN'（屏幕），效果更柔和
    mix_001.clamp_factor = True
    mix_001.clamp_result = False
    mix_001.data_type = 'RGBA'
    mix_001.factor_mode = 'UNIFORM'
    # Factor_Float（混合因子）
    # 控制发光边缘与原图的混合强度
    # 值越大，发光效果越明显
    mix_001.inputs[0].default_value = 0.8425413966178894

    # Set locations
    neon_edge_detect_1.nodes["Group Output"].location = (277.2451171875, 115.95404052734375)
    neon_edge_detect_1.nodes["Render Layers"].location = (-1101.758056640625, 247.9917449951172)
    neon_edge_detect_1.nodes["Reroute"].location = (100.0, -35.0)
    neon_edge_detect_1.nodes["Viewer"].location = (330.2132263183594, 21.597829818725586)
    neon_edge_detect_1.nodes["Dilate/Erode"].location = (-698.2066040039062, 355.2695617675781)
    neon_edge_detect_1.nodes["Dilate/Erode.001"].location = (-728.360595703125, 48.23353576660156)
    neon_edge_detect_1.nodes["Mix"].location = (-476.8298645019531, 343.6850891113281)
    neon_edge_detect_1.nodes["Glare"].location = (-275.08111572265625, 306.0980529785156)
    neon_edge_detect_1.nodes["Mix.001"].location = (-54.304874420166016, 136.04855346679688)

    # Set dimensions
    neon_edge_detect_1.nodes["Group Output"].width  = 140.0
    neon_edge_detect_1.nodes["Group Output"].height = 100.0

    neon_edge_detect_1.nodes["Render Layers"].width  = 240.0
    neon_edge_detect_1.nodes["Render Layers"].height = 100.0

    neon_edge_detect_1.nodes["Reroute"].width  = 14.5
    neon_edge_detect_1.nodes["Reroute"].height = 100.0

    neon_edge_detect_1.nodes["Viewer"].width  = 140.0
    neon_edge_detect_1.nodes["Viewer"].height = 100.0

    neon_edge_detect_1.nodes["Dilate/Erode"].width  = 140.0
    neon_edge_detect_1.nodes["Dilate/Erode"].height = 100.0

    neon_edge_detect_1.nodes["Dilate/Erode.001"].width  = 140.0
    neon_edge_detect_1.nodes["Dilate/Erode.001"].height = 100.0

    neon_edge_detect_1.nodes["Mix"].width  = 140.0
    neon_edge_detect_1.nodes["Mix"].height = 100.0

    neon_edge_detect_1.nodes["Glare"].width  = 140.0
    neon_edge_detect_1.nodes["Glare"].height = 100.0

    neon_edge_detect_1.nodes["Mix.001"].width  = 140.0
    neon_edge_detect_1.nodes["Mix.001"].height = 100.0


    # -------------------------------------------------------------------
    # 节点连接（数据流）
    # 数据流向：
    # Render Layers (Alpha) -> [Dilate] -> [Mix(Difference)] -> [Glare] -> [Mix(Mix)] -> Reroute -> [Output/Viewer]
    #                    \-> [Erode] -/
    # Render Layers (Image) ------------------------------------------> [Mix(Mix)] -/
    # 
    # 核心公式：Final = Original + Glare(Dilated - Eroded)
    # -------------------------------------------------------------------
    # Initialize neon_edge_detect_1 links

    # reroute.Output -> group_output.Image
    # 将最终霓虹边缘效果输出到节点组
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Reroute"].outputs[0],
        neon_edge_detect_1.nodes["Group Output"].inputs[0]
    )
    # reroute.Output -> viewer.Image
    # 同时输出到 Viewer 节点，方便在编辑器中预览
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Reroute"].outputs[0],
        neon_edge_detect_1.nodes["Viewer"].inputs[0]
    )
    # render_layers.Alpha -> dilate_erode.Mask
    # 【第二阶段】将 Alpha 通道输入到扩张节点
    # Alpha 通道包含了物体的轮廓信息
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Render Layers"].outputs[1],
        neon_edge_detect_1.nodes["Dilate/Erode"].inputs[0]
    )
    # render_layers.Alpha -> dilate_erode_001.Mask
    # 【第三阶段】将 Alpha 通道输入到收缩节点
    # 同一个源，但处理方向相反
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Render Layers"].outputs[1],
        neon_edge_detect_1.nodes["Dilate/Erode.001"].inputs[0]
    )
    # dilate_erode.Mask -> mix.A
    # 【第四阶段】将扩张结果连接到差值节点的 A 输入（上方插孔）
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Dilate/Erode"].outputs[0],
        neon_edge_detect_1.nodes["Mix"].inputs[6]
    )
    # dilate_erode_001.Mask -> mix.B
    # 【第四阶段】将收缩结果连接到差值节点的 B 输入（下方插孔）
    # 执行：扩张图像 - 收缩图像 = 边缘轮廓线
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Dilate/Erode.001"].outputs[0],
        neon_edge_detect_1.nodes["Mix"].inputs[7]
    )
    # mix.Result -> glare.Image
    # 【第五阶段】将提取的边缘轮廓输入到眩光节点
    # 为边缘添加发光效果
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Mix"].outputs[2],
        neon_edge_detect_1.nodes["Glare"].inputs[0]
    )
    # render_layers.Image -> mix_001.B
    # 【第六阶段】将原始图像连接到最终混合节点的 B 输入（下方插孔）
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Render Layers"].outputs[0],
        neon_edge_detect_1.nodes["Mix.001"].inputs[7]
    )
    # mix_001.Result -> reroute.Input
    # 【第六阶段完成】将最终合成结果传递给 Reroute 节点
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Mix.001"].outputs[2],
        neon_edge_detect_1.nodes["Reroute"].inputs[0]
    )
    # glare.Image -> mix_001.A
    # 【第六阶段】将发光边缘连接到最终混合节点的 A 输入（上方插孔）
    # 执行：原始图像 + 发光边缘 = 最终霓虹边缘效果
    neon_edge_detect_1.links.new(
        neon_edge_detect_1.nodes["Glare"].outputs[0],
        neon_edge_detect_1.nodes["Mix.001"].inputs[6]
    )

    return neon_edge_detect_1


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names : dict[typing.Callable, str] = {}

    neon_edge_detect = neon_edge_detect_1_node_group(node_tree_names)
    node_tree_names[neon_edge_detect_1_node_group] = neon_edge_detect.name

