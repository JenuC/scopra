#!/usr/bin/env python3
"""
Setup script for Scopra Image Processing
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

# Read requirements
requirements = []
with open("requirements.txt", "r") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="scopra",
    version="1.0.0",
    author="Scopra Team",
    author_email="team@scopra.com",
    description="White balancing and background correction for RGBA images with TOML configuration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/scopra/scopra",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Image Processing",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-asyncio>=0.18.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
        "test": [
            "pytest>=6.0",
            "pytest-asyncio>=0.18.0",
            "pillow>=8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "scopra=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "scopra": ["*.toml"],
    },
    keywords="image processing white balance background correction rgba opencv fastapi toml",
    project_urls={
        "Bug Reports": "https://github.com/scopra/scopra/issues",
        "Source": "https://github.com/scopra/scopra",
        "Documentation": "https://github.com/scopra/scopra#readme",
    },
) 