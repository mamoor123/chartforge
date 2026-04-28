from setuptools import setup, find_packages

setup(
    name="chartforge",
    version="1.0.0",
    description="Publication-quality chart generator — upload data, customize, export",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="mamoor123",
    license="MIT",
    url="https://github.com/mamoor123/chartforge",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "streamlit>=1.30.0",
        "pandas>=2.0.0",
        "plotly>=5.18.0",
        "numpy>=1.24.0",
        "openpyxl>=3.1.0",
        "pyarrow>=14.0.0",
        "kaleido>=0.2.1",
    ],
    extras_require={
        "dev": ["pytest>=7.0.0"],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Scientific/Engineering :: Visualization",
    ],
)
