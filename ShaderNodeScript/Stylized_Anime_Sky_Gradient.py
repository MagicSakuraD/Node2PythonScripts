import bpy
import mathutils
import os
import typing


# -------------------------------------------------------------------
# 世界环境初始化
# 创建一个新的 World 对象，用于控制场景的整体光照和背景
# -------------------------------------------------------------------
world = bpy.data.worlds.new(name="World")
if bpy.app.version < (5, 0, 0):
    world.use_nodes = True

# 太阳光角度设置（控制太阳在天空中的位置）
world.sun_angle = 0.009180432185530663
# 太阳阴影过滤半径（影响阴影边缘的柔和度）
world.sun_shadow_filter_radius = 1.0
# 太阳阴影抖动过模糊（抗锯齿相关）
world.sun_shadow_jitter_overblur = 0.0
# 太阳阴影最大分辨率
world.sun_shadow_maximum_resolution = 0.0010000000474974513
# 太阳阈值（控制太阳的可见性）
world.sun_threshold = 10.0
# 是否使用 Eevee 有限体积（体积光效果）
world.use_eevee_finite_volume = False
# 是否使用太阳阴影
world.use_sun_shadow = False
# 是否使用太阳阴影抖动
world.use_sun_shadow_jitter = False
# 光照探针分辨率
world.probe_resolution = '1024'
# 世界基础颜色（深灰色，作为环境光的基调）
world.color = (0.05087608844041824, 0.05087608844041824, 0.05087608844041824)
world.lightgroup = ""


def shader_nodetree_node_group(node_tree_names: dict[typing.Callable, str]):
    """
    初始化风格化二次元天空渐变 Shader 节点组
    
    这个函数创建了一个完整的 World Shader 节点树，用于生成
    风格化的二次元天空渐变效果。核心思路是：
    
    1. 使用 Texture Coordinate 获取世界空间的坐标
    2. 通过 Mapping 节点调整坐标的变换（位置、旋转、缩放）
    3. Gradient Texture 生成基础的渐变纹理
    4. Color Ramp 将渐变映射到二次元风格的色彩（蓝->紫->红->橙）
    5. Background 节点将颜色应用到世界背景
    6. World Output 输出最终效果
    
    这种技术路线在二次元渲染中非常常见，因为它能快速生成
    具有强烈视觉冲击力的天空背景，而不需要复杂的物理计算。
    """
    shader_nodetree = world.node_tree

    # 清空现有节点，从干净的状态开始构建
    for node in shader_nodetree.nodes:
        shader_nodetree.nodes.remove(node)
    shader_nodetree.color_tag = 'NONE'
    shader_nodetree.description = ""
    shader_nodetree.default_group_node_width = 140
    
    # -------------------------------------------------------------------
    # 第一阶段：输出节点
    # World Output 是节点树的终点，所有效果最终都会汇聚到这里
    # -------------------------------------------------------------------
    # Node World Output
    world_output = shader_nodetree.nodes.new("ShaderNodeOutputWorld")
    world_output.name = "World Output"
    world_output.is_active_output = True
    world_output.target = 'ALL'

    # -------------------------------------------------------------------
    # 第二阶段：背景节点
    # Background 节点决定了天空的颜色和强度
    # 这是整个效果的核心输出节点
    # -------------------------------------------------------------------
    # Node Background
    background = shader_nodetree.nodes.new("ShaderNodeBackground")
    background.name = "Background"
    # Strength（强度）
    # 控制背景的亮度，1.0 是标准强度
    background.inputs[1].default_value = 1.0

    # -------------------------------------------------------------------
    # 第三阶段：颜色映射
    # Color Ramp 是二次元风格的关键节点
    # 它将一个数值（0-1）映射到多个颜色，创造出丰富的渐变效果
    # -------------------------------------------------------------------
    # Node Color Ramp
    color_ramp = shader_nodetree.nodes.new("ShaderNodeValToRGB")
    color_ramp.name = "Color Ramp"
    color_ramp.color_ramp.color_mode = 'RGB'
    color_ramp.color_ramp.hue_interpolation = 'NEAR'
    color_ramp.color_ramp.interpolation = 'LINEAR'  # 线性插值，保证渐变平滑

    # 初始化颜色渐变元素
    # 删除默认的第一个元素，然后创建自定义的颜色点
    color_ramp.color_ramp.elements.remove(color_ramp.color_ramp.elements[0])
    
    # 颜色点 0：深蓝色（天空顶部）
    # Position: 0.0 表示渐变的最开始
    color_ramp_cre_0 = color_ramp.color_ramp.elements[0]
    color_ramp_cre_0.position = 0.0
    color_ramp_cre_0.alpha = 1.0
    color_ramp_cre_0.color = (0.004391443450003862, 0.37626227736473083, 0.8148466944694519, 1.0)

    # 颜色点 1：紫色（天空中部偏上）
    # Position: 0.5026 表示渐变的中点偏上
    color_ramp_cre_1 = color_ramp.color_ramp.elements.new(0.5026437640190125)
    color_ramp_cre_1.alpha = 1.0
    color_ramp_cre_1.color = (0.3915725648403168, 0.09084172546863556, 0.9301111102104187, 1.0)

    # 颜色点 2：橙红色（天空中部偏下，接近地平线）
    # Position: 0.7757 表示渐变的后半段
    color_ramp_cre_2 = color_ramp.color_ramp.elements.new(0.7756791114807129)
    color_ramp_cre_2.alpha = 1.0
    color_ramp_cre_2.color = (0.9473065733909607, 0.1714411824941635, 0.00802319310605526, 1.0)

    # 颜色点 3：亮橙色（地平线附近，模拟夕阳效果）
    # Position: 1.0 表示渐变的最末端
    color_ramp_cre_3 = color_ramp.color_ramp.elements.new(1.0)
    color_ramp_cre_3.alpha = 1.0
    color_ramp_cre_3.color = (0.9559735655784607, 0.6038274168968201, 0.00749903405085206, 1.0)

    # -------------------------------------------------------------------
    # 第四阶段：渐变纹理生成
    # Gradient Texture 生成基础的渐变数值（0-1）
    # QUADRATIC 模式产生二次曲线渐变，比线性渐变更有层次感
    # -------------------------------------------------------------------
    # Node Gradient Texture
    gradient_texture = shader_nodetree.nodes.new("ShaderNodeTexGradient")
    gradient_texture.name = "Gradient Texture"
    gradient_texture.gradient_type = 'QUADRATIC'  # 二次曲线渐变，更符合二次元审美

    # -------------------------------------------------------------------
    # 第五阶段：坐标变换
    # Mapping 节点控制渐变的方向和位置
    # 通过调整 Location、Rotation、Scale 可以改变天空的渐变方向
    # -------------------------------------------------------------------
    # Node Mapping
    mapping = shader_nodetree.nodes.new("ShaderNodeMapping")
    mapping.name = "Mapping"
    mapping.vector_type = 'POINT'
    # Location（位置偏移）
    # X 轴偏移 0.6，影响渐变的起始位置
    mapping.inputs[1].default_value = (0.5999999642372131, 0.0, 0.0)
    # Rotation（旋转）
    # Y 轴旋转 90 度（1.5708 弧度），将渐变从水平变为垂直
    # 这是关键！让渐变从下往上（地平线到天空顶部）
    mapping.inputs[2].default_value = (0.0, 1.5707963705062866, 0.0)
    # Scale（缩放）
    # 保持 1:1:1 的缩放比例
    mapping.inputs[3].default_value = (1.0, 1.0, 1.0)

    # -------------------------------------------------------------------
    # 第六阶段：纹理坐标获取
    # Texture Coordinate 提供世界空间的坐标信息
    # Generated 输出基于物体/世界的位置生成的坐标
    # -------------------------------------------------------------------
    # Node Texture Coordinate
    texture_coordinate = shader_nodetree.nodes.new("ShaderNodeTexCoord")
    texture_coordinate.name = "Texture Coordinate"
    texture_coordinate.from_instancer = False

    # -------------------------------------------------------------------
    # 节点布局设置
    # 这些位置坐标决定了节点在编辑器中的排列
    # 从右到左：World Output <- Background <- Color Ramp <- Gradient Texture <- Mapping <- Texture Coordinate
    # -------------------------------------------------------------------
    # Set locations
    shader_nodetree.nodes["World Output"].location = (300.0, 300.0)
    shader_nodetree.nodes["Background"].location = (-20.65928077697754, 245.5214385986328)
    shader_nodetree.nodes["Color Ramp"].location = (-492.1016540527344, 376.6684875488281)
    shader_nodetree.nodes["Gradient Texture"].location = (-674.601318359375, 317.0281677246094)
    shader_nodetree.nodes["Mapping"].location = (-1070.9757080078125, 281.4207458496094)
    shader_nodetree.nodes["Texture Coordinate"].location = (-1250.9757080078125, 281.4207458496094)

    # Set dimensions
    shader_nodetree.nodes["World Output"].width = 140.0
    shader_nodetree.nodes["World Output"].height = 100.0

    shader_nodetree.nodes["Background"].width = 140.0
    shader_nodetree.nodes["Background"].height = 100.0

    shader_nodetree.nodes["Color Ramp"].width = 240.0  # 更宽，因为要显示多个颜色点
    shader_nodetree.nodes["Color Ramp"].height = 100.0

    shader_nodetree.nodes["Gradient Texture"].width = 140.0
    shader_nodetree.nodes["Gradient Texture"].height = 100.0

    shader_nodetree.nodes["Mapping"].width = 140.0
    shader_nodetree.nodes["Mapping"].height = 100.0

    shader_nodetree.nodes["Texture Coordinate"].width = 140.0
    shader_nodetree.nodes["Texture Coordinate"].height = 100.0

    # -------------------------------------------------------------------
    # 节点连接（数据流）
    # 数据流向：Texture Coordinate -> Mapping -> Gradient Texture -> Color Ramp -> Background -> World Output
    # 这是整个效果的"血液系统"，每个连接都至关重要
    # -------------------------------------------------------------------
    # Initialize shader_nodetree links

    # background.Background -> world_output.Surface
    # 将背景颜色输出到世界表面
    shader_nodetree.links.new(
        shader_nodetree.nodes["Background"].outputs[0],
        shader_nodetree.nodes["World Output"].inputs[0]
    )
    # gradient_texture.Color -> color_ramp.Factor
    # 渐变纹理的数值（0-1）作为 Color Ramp 的输入因子
    # 这个数值决定了在 Color Ramp 的哪个位置采样颜色
    shader_nodetree.links.new(
        shader_nodetree.nodes["Gradient Texture"].outputs[0],
        shader_nodetree.nodes["Color Ramp"].inputs[0]
    )
    # mapping.Vector -> gradient_texture.Vector
    # 将变换后的坐标传递给渐变纹理
    # 这样渐变的方向和位置就由 Mapping 节点控制了
    shader_nodetree.links.new(
        shader_nodetree.nodes["Mapping"].outputs[0],
        shader_nodetree.nodes["Gradient Texture"].inputs[0]
    )
    # texture_coordinate.Generated -> mapping.Vector
    # 将世界空间坐标传递给 Mapping 节点进行变换
    # Generated 坐标基于物体的位置和大小生成
    shader_nodetree.links.new(
        shader_nodetree.nodes["Texture Coordinate"].outputs[0],
        shader_nodetree.nodes["Mapping"].inputs[0]
    )
    # color_ramp.Color -> background.Color
    # 将 Color Ramp 映射后的颜色传递给背景节点
    # 这是整个效果的核心：将数值渐变转换为视觉上的颜色渐变
    shader_nodetree.links.new(
        shader_nodetree.nodes["Color Ramp"].outputs[0],
        shader_nodetree.nodes["Background"].inputs[0]
    )

    return shader_nodetree


if __name__ == "__main__":
    # Maps node tree creation functions to the node tree 
    # name, such that we don't recreate node trees unnecessarily
    node_tree_names: dict[typing.Callable, str] = {}

    shader_nodetree = shader_nodetree_node_group(node_tree_names)
    node_tree_names[shader_nodetree_node_group] = shader_nodetree.name

