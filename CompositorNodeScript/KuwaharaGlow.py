import bpy
import mathutils
import os
import typing


def kuwaharamakoto_glow_1_node_group(node_tree_names: dict[typing.Callable, str]):
    """
    Kuwahara + Glow 的「新海诚滤镜」节点组

    核心思路：
    - Kuwahara（桑原滤波）负责「画笔感」：
      把写实渲染的细碎纹理抹平，变成一块一块的色块，同时尽量保留物体的大轮廓。
      人话：把 3D 渲染照片变成像水彩 / 油画 / 动画背景的「绘画」。
    - Glare / Bloom（辉光）负责「空气感」：
      让高亮区域产生朦胧的溢光，营造出新海诚、loundraw 那种带雾气的光晕和氛围。

    典型连线流程（合成器里）：
        Render Layers → Kuwahara → Glare(Fog Glow) → Composite / Viewer

    使用建议：
    - 模型别太写实、别堆太多纹理，越简洁、越大块的色面，效果越像插画。
    - Kuwahara 的 Size 越大越容易糊成「近视眼」，慎重。
    - Glare 强度不要拉满，否则整张图会变成一片死白。
    """
    kuwaharamakoto_glow_1 = bpy.data.node_groups.new(type = 'CompositorNodeTree', name = "KuwaharaMakoto Glow")

    kuwaharamakoto_glow_1.color_tag = 'NONE'
    kuwaharamakoto_glow_1.description = ""
    kuwaharamakoto_glow_1.default_group_node_width = 140
    # kuwaharamakoto_glow_1 interface

    # Socket Image
    image_socket = kuwaharamakoto_glow_1.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    image_socket.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket.attribute_domain = 'POINT'
    image_socket.default_input = 'VALUE'
    image_socket.structure_type = 'AUTO'

    # Socket Image
    image_socket_1 = kuwaharamakoto_glow_1.interface.new_socket(name="Image", in_out='INPUT', socket_type='NodeSocketColor')
    image_socket_1.default_value = (0.0, 0.0, 0.0, 1.0)
    image_socket_1.attribute_domain = 'POINT'
    image_socket_1.default_input = 'VALUE'
    image_socket_1.structure_type = 'AUTO'

    # Initialize kuwaharamakoto_glow_1 nodes

    # Node Group Output
    group_output = kuwaharamakoto_glow_1.nodes.new("NodeGroupOutput")
    group_output.name = "Group Output"
    group_output.is_active_output = True

    # Node Render Layers
    render_layers = kuwaharamakoto_glow_1.nodes.new("CompositorNodeRLayers")
    render_layers.name = "Render Layers"
    render_layers.layer = 'ViewLayer'

    # Node Reroute
    reroute = kuwaharamakoto_glow_1.nodes.new("NodeReroute")
    reroute.name = "Reroute"
    reroute.socket_idname = "NodeSocketColor"
    # Node Viewer
    viewer = kuwaharamakoto_glow_1.nodes.new("CompositorNodeViewer")
    viewer.name = "Viewer"
    viewer.ui_shortcut = 0

    # -------------------------------------------------------------------
    # Kuwahara：负责「画」的质感，把照片 / 渲染柔化成画面
    # 先变成画，再加辉光，这个顺序不要反了
    # -------------------------------------------------------------------
    # Node Kuwahara
    kuwahara = kuwaharamakoto_glow_1.nodes.new("CompositorNodeKuwahara")
    kuwahara.name = "Kuwahara"
    # Size（笔触尺寸）
    # 控制虚拟「笔刷」的大小：值越大，色块越大，细节越少
    # 通常 6~15 之间比较像插画；16.0 偏「大笔触」水彩感
    kuwahara.inputs[1].default_value = 16.0
    # Type（类型）
    # Anisotropic：各向异性，沿物体结构方向保留更多形状信息
    kuwahara.inputs[2].default_value = 'Anisotropic'
    # Uniformity（均匀度）
    # 提高后笔触会更「顺着结构」流动，不会乱抹
    kuwahara.inputs[3].default_value = 20
    # Sharpness（锐利度）
    # 控制边缘保留程度：1.0 能在柔和的色块里保住主要轮廓
    kuwahara.inputs[4].default_value = 1.0
    # Eccentricity（偏心率）
    # 控制各向异性形状的拉伸程度，影响「顺着形体」的感觉
    kuwahara.inputs[5].default_value = 1.0
    # High Precision（高精度）
    # 开启会更准，但会更慢；视口卡成 PPT 的时候就先别勾
    kuwahara.inputs[6].default_value = False

    # -------------------------------------------------------------------
    # Glare / Bloom：负责「空气感」和光晕
    # 在已经被 Kuwahara 柔化的画面上叠加辉光，给画面注入「圣光」
    # -------------------------------------------------------------------
    # Node Glare
    glare = kuwaharamakoto_glow_1.nodes.new("CompositorNodeGlare")
    glare.name = "Glare"
    # Type（辉光类型）
    # Fog Glow：雾状辉光，适合大面积柔和的光晕（新海诚味）
    glare.inputs[1].default_value = 'Fog Glow'
    # Quality（质量）
    # High：高质量采样，代价是更耗时
    glare.inputs[2].default_value = 'High'
    # Highlights Threshold（高光阈值）
    # 值越低，越多区域会被视为「高光」参与发光；值高则只让最亮的部分发光
    glare.inputs[3].default_value = 0.5
    # Highlights Smoothness（高光平滑）
    glare.inputs[4].default_value = 0.10000000149011612
    # Clamp Highlights（限制高光）
    glare.inputs[5].default_value = False
    # Maximum Highlights（最大高光数）
    glare.inputs[6].default_value = 10.0
    # Strength（辉光强度）
    # 总体发光的量，1.0 就已经很明显了，别轻易拉爆
    glare.inputs[7].default_value = 1.0
    # Saturation（饱和度）
    # 控制发光的颜色饱和度，1.0 是完全保留
    glare.inputs[8].default_value = 1.0
    # Tint（色调）
    # 发光的颜色；默认白色，如果想做黄昏 / 霓虹可以往暖色或冷色拉
    glare.inputs[9].default_value = (1.0, 1.0, 1.0, 1.0)
    # Size（辉光范围）
    # 越大越「糊」、越像梦境；越小越精细
    glare.inputs[10].default_value = 0.4613259732723236
    # Streaks
    glare.inputs[11].default_value = 4
    # Streaks Angle
    glare.inputs[12].default_value = 0.0
    # Iterations
    glare.inputs[13].default_value = 3
    # Fade
    glare.inputs[14].default_value = 0.8999999761581421
    # Color Modulation
    glare.inputs[15].default_value = 0.25
    # Diagonal Star
    glare.inputs[16].default_value = True
    # Sun Position
    glare.inputs[17].default_value = (0.5, 0.5)
    # Jitter
    glare.inputs[18].default_value = 0.0
    # Kernel Data Type
    glare.inputs[19].default_value = 'Float'
    # Float Kernel
    glare.inputs[20].default_value = 0.0
    # Color Kernel
    glare.inputs[21].default_value = (0.800000011920929, 0.800000011920929, 0.800000011920929, 1.0)

    # Set locations
    kuwaharamakoto_glow_1.nodes["Group Output"].location = (167.2653045654297, 94.76113891601562)
    kuwaharamakoto_glow_1.nodes["Render Layers"].location = (-669.3486938476562, 90.33699798583984)
    kuwaharamakoto_glow_1.nodes["Reroute"].location = (33.726341247558594, 37.55996322631836)
    kuwaharamakoto_glow_1.nodes["Viewer"].location = (242.99851989746094, -6.898545742034912)
    kuwaharamakoto_glow_1.nodes["Kuwahara"].location = (-341.4169006347656, 82.77571868896484)
    kuwaharamakoto_glow_1.nodes["Glare"].location = (-151.10699462890625, 128.32899475097656)

    # Set dimensions
    kuwaharamakoto_glow_1.nodes["Group Output"].width  = 140.0
    kuwaharamakoto_glow_1.nodes["Group Output"].height = 100.0

    kuwaharamakoto_glow_1.nodes["Render Layers"].width  = 240.0
    kuwaharamakoto_glow_1.nodes["Render Layers"].height = 100.0

    kuwaharamakoto_glow_1.nodes["Reroute"].width  = 14.5
    kuwaharamakoto_glow_1.nodes["Reroute"].height = 100.0

    kuwaharamakoto_glow_1.nodes["Viewer"].width  = 140.0
    kuwaharamakoto_glow_1.nodes["Viewer"].height = 100.0

    kuwaharamakoto_glow_1.nodes["Kuwahara"].width  = 150.0
    kuwaharamakoto_glow_1.nodes["Kuwahara"].height = 100.0

    kuwaharamakoto_glow_1.nodes["Glare"].width  = 140.0
    kuwaharamakoto_glow_1.nodes["Glare"].height = 100.0


    # -------------------------------------------------------------------
    # 节点连线：Render Layers → Kuwahara → Glare → Reroute → Output / Viewer
    # 整条链路就是「先变画，再发光，最后输出」
    # -------------------------------------------------------------------
    # Initialize kuwaharamakoto_glow_1 links

    # glare.Image -> reroute.Input
    kuwaharamakoto_glow_1.links.new(
        kuwaharamakoto_glow_1.nodes["Glare"].outputs[0],
        kuwaharamakoto_glow_1.nodes["Reroute"].inputs[0]
    )
    # reroute.Output -> group_output.Image
    kuwaharamakoto_glow_1.links.new(
        kuwaharamakoto_glow_1.nodes["Reroute"].outputs[0],
        kuwaharamakoto_glow_1.nodes["Group Output"].inputs[0]
    )
    # reroute.Output -> viewer.Image
    kuwaharamakoto_glow_1.links.new(
        kuwaharamakoto_glow_1.nodes["Reroute"].outputs[0],
        kuwaharamakoto_glow_1.nodes["Viewer"].inputs[0]
    )
    # render_layers.Image -> kuwahara.Image
    kuwaharamakoto_glow_1.links.new(
        kuwaharamakoto_glow_1.nodes["Render Layers"].outputs[0],
        kuwaharamakoto_glow_1.nodes["Kuwahara"].inputs[0]
    )
    # kuwahara.Image -> glare.Image
    kuwaharamakoto_glow_1.links.new(
        kuwaharamakoto_glow_1.nodes["Kuwahara"].outputs[0],
        kuwaharamakoto_glow_1.nodes["Glare"].inputs[0]
    )

    return kuwaharamakoto_glow_1


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names : dict[typing.Callable, str] = {}

    kuwaharamakoto_glow = kuwaharamakoto_glow_1_node_group(node_tree_names)
    node_tree_names[kuwaharamakoto_glow_1_node_group] = kuwaharamakoto_glow.name

