import logging
import pytest
import re
import subprocess
import sys

import numpy

import rasterio
from rasterio.io import MemoryFile
from rasterio.vrt import WarpedVRT

logging.basicConfig(stream=sys.stderr, level=logging.DEBUG)


@pytest.mark.gdalbin
def test_nodata(tmpdir):
    dst_path = str(tmpdir.join("lol.tif"))
    with rasterio.open("tests/data/RGB.byte.tif") as src:
        with rasterio.open(dst_path, "w", **src.meta) as dst:
            assert dst.nodata == 0.0
            assert dst.meta["nodata"] == 0.0
            assert dst.nodatavals == (0.0, 0.0, 0.0)
    info = subprocess.check_output(["gdalinfo", dst_path])
    pattern = b"Band 1.*?NoData Value=0"
    assert re.search(pattern, info, re.DOTALL) is not None
    pattern = b"Band 2.*?NoData Value=0"
    assert re.search(pattern, info, re.DOTALL) is not None
    pattern = b"Band 2.*?NoData Value=0"
    assert re.search(pattern, info, re.DOTALL) is not None


@pytest.mark.gdalbin
def test_set_nodata(tmpdir):
    dst_path = str(tmpdir.join("lol.tif"))
    with rasterio.open("tests/data/RGB.byte.tif") as src:
        meta = src.meta
        meta["nodata"] = 42
        with rasterio.open(dst_path, "w", **meta) as dst:
            assert dst.nodata == 42
            assert dst.meta["nodata"] == 42
            assert dst.nodatavals == (42, 42, 42)
    info = subprocess.check_output(["gdalinfo", dst_path])
    pattern = b"Band 1.*?NoData Value=42"
    assert re.search(pattern, info, re.DOTALL) is not None
    pattern = b"Band 2.*?NoData Value=42"
    assert re.search(pattern, info, re.DOTALL) is not None
    pattern = b"Band 2.*?NoData Value=42"
    assert re.search(pattern, info, re.DOTALL) is not None


def test_set_mem_inf_nodata():
    with (
        MemoryFile() as mem,
        mem.open(
            driver="GTiff",
            width=1,
            height=1,
            count=1,
            dtype="float32",
            nodata=float("inf"),
        ) as src,
    ):
        assert numpy.isinf(src.nodata)


def test_set_inf_nodata(tmpdir):
    dst_path = str(tmpdir.join("lol.tif"))
    with rasterio.open("tests/data/RGB.byte.tif") as src:
        meta = src.meta
        meta["dtype"] = "float32"
        meta["nodata"] = float("inf")
        with rasterio.open(dst_path, "w", **meta) as dst:
            assert numpy.isinf(dst.nodata)
            assert numpy.isinf(dst.meta["nodata"])
            assert numpy.isinf(dst.nodatavals).all()


def test_set_mem_nan_nodata():
    with (
        MemoryFile() as mem,
        mem.open(
            driver="GTiff",
            width=1,
            height=1,
            count=1,
            dtype="float32",
            nodata=float("nan"),
        ) as src,
    ):
        assert numpy.isnan(src.nodata)


def test_set_nan_nodata(tmpdir):
    dst_path = str(tmpdir.join("lol.tif"))
    with rasterio.open("tests/data/RGB.byte.tif") as src:
        meta = src.meta
        meta["dtype"] = "float32"
        meta["nodata"] = float("nan")
        with rasterio.open(dst_path, "w", **meta) as dst:
            assert numpy.isnan(dst.nodata)
            assert numpy.isnan(dst.meta["nodata"])
            assert numpy.isnan(dst.nodatavals).all()


# Nodata values of 64-bit integer bands that a float can't represent, or
# that GDAL writes in exponential notation when they're given as a double.
int64_nodata = pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("int64", -(2**63)),
        ("int64", 2**63 - 1),
        ("int64", 2**53 + 1),
        ("int64", -9999),
        ("uint64", 2**64 - 1),
        ("uint64", 2**53 + 1),
        ("uint64", 0),
    ],
)


@int64_nodata
def test_int64_nodata_roundtrip(tmp_path, dtype, nodata):
    """Nodata values of 64-bit integer bands are written and read exactly."""
    dst_path = tmp_path / "test.tif"
    data = numpy.array([[[nodata, 9], [1, nodata]]], dtype=dtype)

    with rasterio.open(
        dst_path,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=1,
        dtype=dtype,
        nodata=nodata,
    ) as dst:
        assert dst.nodata == nodata
        dst.write(data)

    with rasterio.open(dst_path) as src:
        assert src.nodata == nodata
        assert src.nodatavals == (nodata,)
        assert src.profile["nodata"] == nodata
        assert (src.read(masked=True).mask == (data == nodata)).all()


@int64_nodata
def test_int64_nodata_setter(tmp_path, dtype, nodata):
    """Nodata values of 64-bit integer bands can be changed in r+ mode."""
    dst_path = tmp_path / "test.tif"
    with rasterio.open(
        dst_path, "w", driver="GTiff", width=1, height=1, count=1, dtype=dtype
    ) as dst:
        assert dst.nodata is None

    with rasterio.open(dst_path, "r+") as dst:
        dst.nodata = nodata

    with rasterio.open(dst_path) as src:
        assert src.nodata == nodata


@int64_nodata
def test_int64_nodata_buffered(tmp_path, dtype, nodata):
    """Nodata values are kept by drivers that only support creating copies."""
    dst_path = tmp_path / "test.tif"
    with rasterio.open(
        dst_path,
        "w",
        driver="COG",
        width=1,
        height=1,
        count=1,
        dtype=dtype,
        nodata=nodata,
    ) as dst:
        dst.write(numpy.array([[[nodata]]], dtype=dtype))

    with rasterio.open(dst_path) as src:
        assert src.nodata == nodata


def test_int64_nodata_warped_vrt():
    """A WarpedVRT of an int64 dataset has the nodata value of its source."""
    nodata = -(2**63)
    with MemoryFile() as mem:
        with mem.open(
            driver="GTiff",
            width=2,
            height=2,
            count=1,
            dtype="int64",
            nodata=nodata,
            crs="EPSG:3857",
            transform=rasterio.Affine(1, 0, 0, 0, -1, 2),
        ) as dst:
            dst.write(numpy.array([[[nodata, 9], [1, nodata]]], dtype="int64"))
        with mem.open() as src, WarpedVRT(src) as vrt:
            assert vrt.nodata == nodata
            assert (vrt.read(masked=True).mask == src.read(masked=True).mask).all()


def test_int64_float_nodata():
    """A float is still accepted as the nodata value of an int64 band."""
    with (
        MemoryFile() as mem,
        mem.open(
            driver="GTiff", width=1, height=1, count=1, dtype="int64", nodata=-9999.0
        ) as dst,
    ):
        assert dst.nodata == -9999
