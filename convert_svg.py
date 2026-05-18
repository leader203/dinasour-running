import os
import subprocess

# SVG转PNG的脚本
svg_dir = r"c:\Users\wujun\PycharmProjects\PythonProject_game\resources\images"
png_dir = r"c:\Users\wujun\PycharmProjects\PythonProject_game\resources\images_png"

# 创建PNG目录
os.makedirs(png_dir, exist_ok=True)

# 使用inkscape或cairosvg转换
# 先尝试用Python的cairosvg
try:
    import cairosvg
    for filename in os.listdir(svg_dir):
        if filename.endswith('.svg'):
            svg_path = os.path.join(svg_dir, filename)
            png_path = os.path.join(png_dir, filename.replace('.svg', '.png'))
            print(f"Converting {filename}...")
            cairosvg.svg2png(url=svg_path, write_to=png_path)
            print(f"  -> {png_path}")
    print("Conversion complete!")
except ImportError:
    print("cairosvg not available, trying alternative method...")
    # 如果cairosvg不可用，尝试使用svglib
    try:
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
        
        for filename in os.listdir(svg_dir):
            if filename.endswith('.svg'):
                svg_path = os.path.join(svg_dir, filename)
                png_path = os.path.join(png_dir, filename.replace('.svg', '.png'))
                print(f"Converting {filename}...")
                drawing = svg2rlg(svg_path)
                if drawing:
                    renderPM.drawToFile(drawing, png_path, 'PNG')
                    print(f"  -> {png_path}")
        print("Conversion complete!")
    except Exception as e:
        print(f"Error: {e}")
        print("Please install GTK+ or Inkscape for SVG support on Windows")
