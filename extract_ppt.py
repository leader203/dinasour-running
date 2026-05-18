from pptx import Presentation

prs = Presentation('期末作业-恐龙快跑-0512.pptx')
for i, slide in enumerate(prs.slides):
    print(f"\n=== Slide {i+1} ===")
    for shape in slide.shapes:
        if hasattr(shape, 'text') and shape.text.strip():
            print(shape.text)
