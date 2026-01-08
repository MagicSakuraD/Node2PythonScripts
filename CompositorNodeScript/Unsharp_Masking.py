import bpy
import mathutils
import os
import typing


def compositor_nodes_1_node_group(node_tree_names: dict[typing.Callable, str]):
    """
    手动 USM 锐化 (Unsharp Masking) - "以退为进"的锐化术
    
    这是最经典的"否定之否定"。你想要画面更清晰，第一步却要是让它模糊？
    没错，这就是辩证法。
    
    【原理逻辑 - 正反合的三段论】
    
    正 (Thesis)：原始图像
        这是我们的起点，未经处理的渲染结果。
    
    反 (Antithesis)：制造模糊，提取差异
        1. 对原始图像进行模糊（Blur），丢失细节
        2. 用原始图像 减去 模糊后的图像
        3. 此时你得到的全是"差值"，也就是图像的边缘轮廓（高频信息）
        4. 现在的预览画面应该是一片黑，只有物体的白色轮廓线，这就是被你提取出的"灵魂"
    
    合 (Synthesis)：强化边缘，最终锐化
        把提取出来的这些"边缘"，重新加回到原始图像上
        结果：边缘被强化了，画面看起来反而更锐利了
    
    【技术路线】
    Render Layers -> Blur -> Mix(Subtract) -> Mix(Add) -> Output
    
    警告：别把 Factor 调太高，否则画面会充满了噪点，看起来脏兮兮的。
    """
    compositor_nodes_1 = bpy.data.node_groups.new(type='CompositorNodeTree', name="Compositor Nodes")

    compositor_nodes_1.color_tag = 'NONE'
    compositor_nodes_1.description = ""
    compositor_nodes_1.default_group_node_width = 140
    # compositor_nodes_1 interface

    # Socket Image
    image_socket = compositor_nodes_1.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    image_socket.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket.attribute_domain = 'POINT'
    image_socket.default_input = 'VALUE'
    image_socket.structure_type = 'AUTO'

    # Socket Image
    image_socket_1 = compositor_nodes_1.interface.new_socket(name="Image", in_out='INPUT', socket_type='NodeSocketColor')
    image_socket_1.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket_1.attribute_domain = 'POINT'
    image_socket_1.default_input = 'VALUE'
    image_socket_1.structure_type = 'AUTO'

    # Initialize compositor_nodes_1 nodes

    # Node Group Output
    group_output = compositor_nodes_1.nodes.new("NodeGroupOutput")
    group_output.name = "Group Output"
    group_output.is_active_output = True

    # -------------------------------------------------------------------
    # 第一阶段：准备节点 (Thesis - 正)
    # Render Layers 是锐化处理的输入源，提供原始渲染图像
    # -------------------------------------------------------------------
    # Node Render Layers
    render_layers = compositor_nodes_1.nodes.new("CompositorNodeRLayers")
    render_layers.name = "Render Layers"
    render_layers.layer = 'ViewLayer'

    # Node Reroute
    # 用于将最终结果同时输出到 Group Output 和 Viewer
    reroute = compositor_nodes_1.nodes.new("NodeReroute")
    reroute.name = "Reroute"
    reroute.socket_idname = "NodeSocketColor"
    # Node Viewer
    # 用于在编辑器中预览锐化效果
    viewer = compositor_nodes_1.nodes.new("CompositorNodeViewer")
    viewer.name = "Viewer"
    viewer.ui_shortcut = 0

    # -------------------------------------------------------------------
    # 第二阶段：制造"反" (Antithesis - 反)
    # 对原始图像进行模糊处理，这是"以退为进"的第一步
    # 模糊会丢失细节，但同时也为我们提取边缘信息做准备
    # -------------------------------------------------------------------
    # Node Blur
    blur = compositor_nodes_1.nodes.new("CompositorNodeBlur")
    blur.name = "Blur"
    # Size（模糊半径）
    # X 和 Y 的 Size 建议设为 2~5 左右（不要太大）
    # 这里设置为 8.45，可以根据需要调整
    # 值越大，模糊越强，提取的边缘越粗
    blur.inputs[1].default_value = (8.449999809265137, 0.0)
    # Type（模糊类型）
    # Fast Gaussian：快速高斯模糊，性能好，效果自然
    blur.inputs[2].default_value = 'Fast Gaussian'
    # Extend Bounds（扩展边界）
    blur.inputs[3].default_value = False
    # Separable（可分离）
    # 启用可分离模式，提高性能
    blur.inputs[4].default_value = True

    # -------------------------------------------------------------------
    # 第三阶段：提取差异 (Antithesis - 反的完成)
    # 这是整个锐化技术的核心：用原始图像减去模糊图像
    # 结果：得到图像的边缘轮廓（高频信息）
    # 此时的预览画面应该是一片黑，只有物体的白色轮廓线
    # -------------------------------------------------------------------
    # Node Mix
    mix = compositor_nodes_1.nodes.new("ShaderNodeMix")
    mix.name = "Mix"
    mix.blend_type = 'SUBTRACT'  # 减法模式：A - B
    mix.clamp_factor = True
    mix.clamp_result = False
    mix.data_type = 'RGBA'
    mix.factor_mode = 'UNIFORM'
    # Factor_Float（混合因子）
    # 控制减法的强度，1.0 表示完全减法
    # 这里设为 0.82，稍微柔和一些
    mix.inputs[0].default_value = 0.8232043981552124

    # -------------------------------------------------------------------
    # 第四阶段：最终合成 (Synthesis - 合)
    # 将提取出来的边缘轮廓加回到原始图像上
    # 这是"否定之否定"的最终完成：通过强化边缘，画面反而更锐利了
    # -------------------------------------------------------------------
    # Node Mix.001
    mix_001 = compositor_nodes_1.nodes.new("ShaderNodeMix")
    mix_001.name = "Mix.001"
    mix_001.blend_type = 'ADD'  # 相加模式：A + B
    # 也可以使用 'OVERLAY'（叠加），效果更柔和
    mix_001.clamp_factor = True
    mix_001.clamp_result = False
    mix_001.data_type = 'RGBA'
    mix_001.factor_mode = 'UNIFORM'
    # Factor_Float（混合因子）
    # 控制锐化的强度，这是最关键的参数！
    # 建议范围：0.3 ~ 0.7
    # 警告：别调太高（>0.8），否则画面会充满噪点，看起来脏兮兮的
    # 这里设为 0.59，是一个相对安全的强度
    mix_001.inputs[0].default_value = 0.591160237789154

    # Set locations
    compositor_nodes_1.nodes["Group Output"].location = (277.2451171875, 115.95404052734375)
    compositor_nodes_1.nodes["Render Layers"].location = (-1044.9888916015625, 138.72711181640625)
    compositor_nodes_1.nodes["Reroute"].location = (100.0, -35.0)
    compositor_nodes_1.nodes["Viewer"].location = (330.2132263183594, 21.597829818725586)
    compositor_nodes_1.nodes["Blur"].location = (-631.3236694335938, -29.94492530822754)
    compositor_nodes_1.nodes["Mix"].location = (-392.4971008300781, 298.0875549316406)
    compositor_nodes_1.nodes["Mix.001"].location = (-124.50021362304688, 38.4519157409668)

    # Set dimensions
    compositor_nodes_1.nodes["Group Output"].width  = 140.0
    compositor_nodes_1.nodes["Group Output"].height = 100.0

    compositor_nodes_1.nodes["Render Layers"].width  = 240.0
    compositor_nodes_1.nodes["Render Layers"].height = 100.0

    compositor_nodes_1.nodes["Reroute"].width  = 14.5
    compositor_nodes_1.nodes["Reroute"].height = 100.0

    compositor_nodes_1.nodes["Viewer"].width  = 140.0
    compositor_nodes_1.nodes["Viewer"].height = 100.0

    compositor_nodes_1.nodes["Blur"].width  = 140.0
    compositor_nodes_1.nodes["Blur"].height = 100.0

    compositor_nodes_1.nodes["Mix"].width  = 140.0
    compositor_nodes_1.nodes["Mix"].height = 100.0

    compositor_nodes_1.nodes["Mix.001"].width  = 140.0
    compositor_nodes_1.nodes["Mix.001"].height = 100.0


    # -------------------------------------------------------------------
    # 节点连接（数据流）
    # 数据流向：Render Layers -> [Blur] -> [Mix(Subtract)] -> [Mix(Add)] -> Reroute -> [Output/Viewer]
    # 这是整个锐化效果的"血液系统"
    # -------------------------------------------------------------------
    # Initialize compositor_nodes_1 links

    # reroute.Output -> group_output.Image
    # 将最终锐化结果输出到节点组
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Reroute"].outputs[0],
        compositor_nodes_1.nodes["Group Output"].inputs[0]
    )
    # reroute.Output -> viewer.Image
    # 同时输出到 Viewer 节点，方便在编辑器中预览
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Reroute"].outputs[0],
        compositor_nodes_1.nodes["Viewer"].inputs[0]
    )
    # render_layers.Image -> blur.Image
    # 【第二阶段】将原始图像输入到模糊节点
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Render Layers"].outputs[0],
        compositor_nodes_1.nodes["Blur"].inputs[0]
    )
    # blur.Image -> mix.B
    # 【第三阶段】将模糊后的图像连接到减法节点的 B 输入（下方插孔）
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Blur"].outputs[0],
        compositor_nodes_1.nodes["Mix"].inputs[7]
    )
    # render_layers.Image -> mix.A
    # 【第三阶段】将原始图像连接到减法节点的 A 输入（上方插孔）
    # 执行：原始图像 - 模糊图像 = 边缘轮廓
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Render Layers"].outputs[0],
        compositor_nodes_1.nodes["Mix"].inputs[6]
    )
    # mix_001.Result -> reroute.Input
    # 【第四阶段完成】将最终锐化结果传递给 Reroute 节点
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Mix.001"].outputs[2],
        compositor_nodes_1.nodes["Reroute"].inputs[0]
    )
    # render_layers.Image -> mix_001.A
    # 【第四阶段】将原始图像连接到加法节点的 A 输入（上方插孔）
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Render Layers"].outputs[0],
        compositor_nodes_1.nodes["Mix.001"].inputs[6]
    )
    # mix.Result -> mix_001.B
    # 【第四阶段】将提取的边缘轮廓连接到加法节点的 B 输入（下方插孔）
    # 执行：原始图像 + 边缘轮廓 = 锐化后的图像
    compositor_nodes_1.links.new(
        compositor_nodes_1.nodes["Mix"].outputs[2],
        compositor_nodes_1.nodes["Mix.001"].inputs[7]
    )

    return compositor_nodes_1


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names : dict[typing.Callable, str] = {}

    compositor_nodes = compositor_nodes_1_node_group(node_tree_names)
    node_tree_names[compositor_nodes_1_node_group] = compositor_nodes.name

