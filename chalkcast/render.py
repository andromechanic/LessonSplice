"""Manim rendering backend."""


def check_installation(directory):
    import av
    from manim import MathTypst, Text, tempconfig

    with tempconfig({"media_dir": directory}):
        Text("Chalkcast", font="sans-serif")
        MathTypst("frac(1, 2)")
    av.Codec("libx264", "w")


def setup_clip(directory):
    from manim import Create, MathTypst, Scene, tempconfig

    class SanityClip(Scene):
        def construct(self):
            self.play(Create(MathTypst("frac(1, 2) + frac(1, 2) = 1")), run_time=1)
            self.wait(1)

    with tempconfig({"media_dir": str(directory), "quality": "low_quality", "output_file": "setup"}):
        SanityClip().render()
