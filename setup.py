from setuptools import setup, find_packages

setup(
    name="moonpay-py",
    version="0.1.0",
    description="A Pythonic wrapper around the MoonPay CLI",
    author="MoonPay Hackathon",
    author_email="karifin@moonpay.com",
    url="https://github.com/moonpay/moonpay-py",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[],  # stdlib only
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
