#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from setuptools import setup  # pylint: disable=import-error
from setuptools import find_packages

setup(name="hero-op-rl",
		version="0.0.1",
		description="Heroes of Might and Magic inspired roguelike tower climbing game",
		packages=find_packages(),
		install_requires=[
			"pygame>=2.5.0",
			"numpy>=1.24.0",
		],
		entry_points={
			"console_scripts": [
				"hero-op-rl=game.main:main",
			],
		},
		classifiers=[
				"Development Status :: 3 - Alpha",
				"Intended Audience :: Developers",
				"Operating System :: POSIX",
				"Programming Language :: Python :: 3.12.3",
		],
		)

# vim: tabstop=4 shiftwidth=4
