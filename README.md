### Script for emulating 0MQ data stream 

### Description
Simulates (random) data and metadata stream from data acquisition software and the detector.

Metadata is published at localhost (127.0.0.1), port 50001 as s json-serialized dictionary.
Structure of metadata is represented by dataclass ScanMD.

Data is published at localhost, port 50002 as a numpy array accompanied by metadata. 
Shape of the generated frames is passed as a parameter when instantiating publisher class
(at the bottom of the script). 

### Requirements
The script was tested in the python 3.10.18 environment with following packages installed:

```
numba==0.62.1
numpy==2.2.6
pyzmq==27.1.0
```

### Usage
In your python environment, run:

`python emulate_data_stream.py`n