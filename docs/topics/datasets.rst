Advanced Datasets
=================

The analogy of Python file objects influences the design of Rasterio dataset
objects. Datasets of a few different kinds exist and the canonical way to
obtain one is to call :func:`rasterio.open` with a path-like object or URI-like
identifier, a mode (such as "r" or "w"), and other keyword arguments.

Dataset Identifiers
-------------------

Datasets in a computer's filesystem are identified by paths, "file" URLs,
or instances of ``pathlib.Path``. The following are equivalent.

* ``'/path/to/file.tif'``
* ``'file:///path/to/file.tif'``
* ``pathlib.Path('/path/to/file.tif')``

Datasets within a local zip file are identified using the "zip" scheme from
`Apache Commons VFS <https://commons.apache.org/proper/commons-vfs/filesystems.html#Zip_Jar_and_Tar>`__.

* ``'zip:///path/to/file.zip!/folder/file.tif'``
* ``'zip+file:///path/to/file.zip!/folder/file.tif'``

Note that ``!`` is the separator between the path of the archive file and the
path within the archive file. Also note that his kind of identifier can't be expressed using
pathlib.

Similarly, variables of a netCDF dataset can be accessed using "netcdf" scheme
identifiers.

``'netcdf:/path/to/file.nc:variable'``

Datasets on the web are identified by "http" or "https" URLs such as

* ``'https://example.com/file.tif'``
* ``'https://landsat-pds.s3.amazonaws.com/L8/139/045/LC81390452014295LGN00/LC81390452014295LGN00_B1.TIF'``

Datasets within a zip file on the web
are identified using a "zip+https" scheme and paths separated by ``!`` as above.
For example:

``'zip+https://example.com/file.tif&p=x&q=y!/folder/file.tif'``

Datasets on AWS S3 may be identified using "s3" scheme identifiers.

``'s3://landsat-pds/L8/139/045/LC81390452014295LGN00/LC81390452014295LGN00_B1.TIF'``

Resources in other cloud storage systems will be similarly supported.

Modifying dataset attributes
----------------------------

Some dataset attributes can be modified after a dataset has been created.
This requires opening the dataset in a mode that allows writing, such as
``"r+"`` for an existing dataset or ``"w"`` for a new one; assigning to
these attributes of a dataset opened read-only (mode ``"r"``) raises
``rasterio.errors.DatasetAttributeError``. The modifiable attributes are:

``transform``
    The dataset's georeferencing transformation matrix, an
    :class:`affine.Affine` instance. Assign a new matrix to change it, as
    in ``dataset.transform = Affine(30.0, 0.0, 500000.0, 0.0, -30.0,
    4000000.0)``.

``crs``
    The dataset's coordinate reference system. Assign a
    :class:`rasterio.crs.CRS` instance, an EPSG code string such as
    ``"EPSG:32633"``, or a WKT string.

``descriptions``
    A description for each band. Assign a sequence with one description
    (or ``None``) for every band, as in
    ``dataset.descriptions = ("red", "green", "blue")``, or set a single
    band's description with :meth:`~.DatasetWriter.set_band_description`.

``units``
    A units string for each band. Assign a sequence with one units string
    (or ``None``) for every band, as in ``dataset.units = ("meters",)``, or
    set a single band's units with :meth:`~.DatasetWriter.set_band_unit`.

``scales`` and ``offsets``
    The scale and offset for each band, used to convert stored values to
    real-world values. Assign a sequence with one value for every band.

Tags are not attributes, but the tags of a dataset or of one of its bands
can likewise be modified after creation with
:meth:`~.DatasetWriter.update_tags`; see :doc:`tags`.

Other attributes, such as ``width``, ``height``, ``count``, ``dtypes``,
and ``driver``, are fixed when the dataset is created and cannot be
changed afterwards. To change them, create a new dataset with the desired
profile and copy the data into it.
