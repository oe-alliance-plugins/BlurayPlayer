from re import search
from setuptools import Extension, setup
import setup_translate

pkg = 'Extensions.BlurayPlayer'
with open('BlurayPlayer/__init__.py', encoding='utf-8') as f:
    version = search(r'__version__ = "([^"]+)"', f.read()).group(1)  # The version is only kept there.

setup(name='enigma2-plugin-extensions-blurayplayer',
       version=version,
       description='Play Blu-ray discs, folders and ISO images',
       package_dir={pkg: 'BlurayPlayer'},
       packages=[pkg],
       package_data={pkg: ['*.png', '*.xml', 'locale/*/LC_MESSAGES/*.mo']},
       ext_modules=[Extension(pkg + '.blurayinfo', sources=['BlurayPlayer/blurayinfo.c'], libraries=['bluray', 'udfread'])],
       cmdclass=setup_translate.cmdclass,  # for translation
      )
