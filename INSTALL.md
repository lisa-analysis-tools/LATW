# Installing the software for these tutorials

There are two ways.

- **To follow the workshop: use the container.** It is the same on Linux, macOS and
  Windows. You compile nothing.
- **To change the packages themselves: install from source** (second part of this page).

A container is a small Linux system in a box. The program that runs it is called Docker.

## The container

You need about 4 GB of free disk space, and 4 GB of memory that Docker may use. Do steps 1 to 3
before the workshop: many people who download at the same time are too much for its network.

### 1. Install Docker

- macOS and Windows: [Docker Desktop](https://docs.docker.com/desktop/). On Windows it uses
  WSL2, and its installer sets that up.
- Linux: [Docker Engine](https://docs.docker.com/engine/install/).

Start it, open a terminal (on Windows: PowerShell), and type

```
docker run --rm hello-world
```

It worked if you read `Hello from Docker!`.

### 2. Start the container

The same line for macOS, Linux and Windows:

```
docker run --rm -it -p 127.0.0.1:8888:8888 -v latw:/home/latw/LATW ghcr.io/lisa-analysis-tools/latw:workshop
```

The first time, this downloads about 0.7 GB. You need no account. It worked if you see an address like
`http://127.0.0.1:8888/lab?token=...`. Open it in your browser. The window is JupyterLab, with the
folder `tutorials` on the left.

### 3. Check it

Open `tutorials/00a_InstallCheck.ipynb`. In the menu *Run*, choose *Run All Cells*. After about
30 seconds the last cell says `EVERYTHING WORKS`, or it says what is missing.

### Stop, and start again

Press Ctrl-C twice in the terminal to stop. The command of step 2 starts it again, without a
download.

**Your work is kept**: what you change, and every file that you make next to the folder `tutorials`
or in it. Docker keeps it in a volume with the name `latw`. To get a file onto your computer, click on
it with the right mouse button in JupyterLab, and choose *Download*.

To get a newer version, first download the files that you want to keep. Then these two lines throw away
the volume with your changes, and load the newest image:

```
docker volume rm latw
docker pull ghcr.io/lisa-analysis-tools/latw:workshop
```

### The tutorials with EMRIs

Extreme mass-ratio inspirals need a file of 5.1 GB, and all of it is loaded into memory. So the
image above leaves it out. The EMRI cell of tutorial 06 and exercise X2 stop with the message that a
file `ZNAmps_l10_m10_n55_DS2Outer.h5` is not found. Go on with the next section; the results are on
GitHub.

With this file, 06 and X2 take 8 GB of memory. If your computer has 16 GB or more, you can build an
image with it. This downloads 6 GB:

```
docker build -t latw:full "https://github.com/lisa-analysis-tools/LATW.git#dev"
docker run --rm -it -p 127.0.0.1:8888:8888 -v latw-full:/home/latw/LATW latw:full
```

Allow Docker to use 10 GB of memory (next section).

### If something goes wrong

| What you see | What to do |
|---|---|
| `Cannot connect to the Docker daemon` | Start Docker Desktop. On Linux: `sudo systemctl start docker` |
| `permission denied` on Linux | Put `sudo` before `docker` |
| `port is already allocated` | Write `-p 127.0.0.1:8889:8888` in step 2, and use 8889 in the address |
| `The kernel appears to have died` | Not enough memory. First close the notebooks that you no longer need: menu *Kernel*, *Shut Down All Kernels*. Then give Docker more: on macOS in Docker Desktop, *Settings*, *Resources*; on Windows see below |
| `no space left on device` | `docker system prune` removes what Docker no longer uses |

On Windows, WSL2 sets the memory limit. Put these two lines into the file `.wslconfig` in your user
folder, run `wsl --shutdown`, and start Docker Desktop again:

```
[wsl2]
memory=6GB
```

### Build the image yourself

You do not need this for the workshop. It makes the same image from the public sources: it downloads
about 1 GB and compiles seven packages. That takes 3 minutes on a machine with four fast processor cores,
and much longer on some laptops. You need 2 GB more on the disk.

```
docker build -t latw:small --target small "https://github.com/lisa-analysis-tools/LATW.git#dev"
```

Then write `latw:small` in step 2 instead of `ghcr.io/lisa-analysis-tools/latw:workshop`. What is inside,
and under which licences: [container/NOTICE.md](container/NOTICE.md).

## From source

This is for people who want to change the packages. It works on Linux and on Macs with an Apple
processor. On Windows, do it inside WSL2. On a Mac with an Intel processor use the container: the
black hole waveforms need a version of JAX that does not exist for it.

You need [conda](https://conda-forge.org/download/), and on a Mac also the command line tools
(`xcode-select --install`). Then:

```
mkdir lisa
cd lisa
git clone -b dev https://github.com/lisa-analysis-tools/LATW.git
git clone -b dev https://github.com/lisa-analysis-tools/lisa-analysis-tools.git LISAanalysistools
conda env create -f LATW/environment.yml
conda activate lisatools
GBGPU_WITH_SHAREDMEM=ON bash LISAanalysistools/install.sh
pip install chainconsumer "enchilada>=0.4,<0.5"
```

`install.sh` clones the other packages next to these two, and compiles all of them. It downloads 1 GB,
and takes about as long as building the image. It worked if it ends with `==> done`.
`GBGPU_WITH_SHAREDMEM=ON` adds the kernels that tutorials 04, 06, 10, 11, X1 and X6 use.

Now open the install check, and run all its cells:

```
jupyter lab LATW/tutorials/00a_InstallCheck.ipynb
```

- A change in a Python file is active at once, in the next Python session.
- After a change in a C++ file, run `install.sh` again.
- The first cell with an EMRI downloads the file of 5.1 GB.
- Tutorial 08 says more about developing.

`install.sh` takes the newest state of the development branches. The container is built from the
fixed commits in [container/pins.txt](container/pins.txt).
