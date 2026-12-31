"""One module under art/sprites/ is one family: the frames and whole-screen pictures it draws."""
from PIL import Image


class Family:
    def __init__(self):
        self.frames = {}
        self.screens = {}

    def frame(self, name, w, h, **args):
        """@family.frame('shelf', 16, 16): the function draws on a clear image of that size.

        Stack it to draw several frames with one function; extra arguments are passed on.
        """
        return self._add(self.frames, name, w, h, args)

    def screen(self, name, w, h):
        """A whole-screen picture, written to its own file <name>.png."""
        return self._add(self.screens, name, w, h, {})

    def _add(self, into, name, w, h, args):
        def register(draw):
            if name in self.frames or name in self.screens:
                raise SystemExit(f'art: the name {name} is used twice')

            def render():
                im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
                draw(im, **args)
                return im

            into[name] = render
            return draw

        return register
