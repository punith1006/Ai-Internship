# Introduction to Linux Environments: OS, Kernel, and Command Line Basics

Welcome to the **Linux Environments & Command Line Basics** teaching session. This guide is designed for a **1-hour interactive session** to introduce you to the fundamentals of operating systems, how Linux works, directory structures, permissions, and essential commands.

---

## 1. Introduction: OS vs. Kernel (10 mins)

An **Operating System (OS)** is a collection of software that manages computer hardware resources and provides common services for computer programs. The **Kernel** is the absolute core of the OS.

### Key Concept Breakdown
*   **The Kernel**: The heart of the OS. It talks directly to the hardware (CPU, RAM, Disks, GPU). It manages memory, schedules which programs run on the CPU, and controls device drivers. You, as a user, never interact with the kernel directly.
*   **User Space**: The environment where user applications run. Web browsers, code editors, and database servers run here. They must request resources from the kernel using **System Calls**.
*   **The Shell (Command Line)**: A special user-space application that acts as an interface between you and the kernel. It reads the commands you type and tells the kernel what to do.

```mermaid
graph TD
    App["Applications (VS Code, Python, etc.)"]
    Shell["Shell / Terminal (bash, zsh)"]
    Kernel["Linux Kernel (Process/Memory Mgmt, Drivers)"]
    Hardware["Hardware (CPU, RAM, GPU, Storage)"]

    App --> Shell
    Shell -->|System Calls| Kernel
    Kernel --> Hardware
```

---

## 2. Containerized Linux vs. Virtual Machines (10 mins)

In this internship, you will be working in a **containerized environment** (like Docker). It is important to know how this differs from a true **Virtual Machine (VM)**.

### VM vs. Container Architecture
*   **Virtual Machine (VM)**: A VM contains a full operating system, including its own separate kernel, virtual memory management, and virtual hardware. This makes VMs heavy, slow to boot, and resource-intensive.
*   **Container**: Containers share the **host machine's kernel**. They do not boot a new kernel; they just run isolated processes on the host. This makes them extremely lightweight, fast, and efficient.

```mermaid
graph TD
    subgraph VM ["Virtual Machine (VM) Structure"]
        VM_App["Applications"]
        VM_OS["Guest OS & Kernel"]
        Hypervisor["Hypervisor (Virtualization)"]
    end

    subgraph Container ["Container Structure"]
        Cont_App["Applications & Libraries"]
        Docker["Container Runtime (Docker/Podman)"]
    end

    HostKernel["Host OS & Shared Kernel"]
    PhysicalHW["Physical Hardware (CPU/GPU)"]

    VM_App --> VM_OS
    VM_OS --> Hypervisor
    Hypervisor --> HostKernel

    Cont_App --> Docker
    Docker --> HostKernel

    HostKernel --> PhysicalHW
```

### Key Differences & Limitations
1.  **Missing `systemd` / `systemctl`**: Traditional Linux systems use a program called `systemd` (managed via `systemctl`) to run and manage background services (like databases or web servers). Containers usually run a single primary process and lack `systemd`. To run services in a container, you start them directly (e.g., running `service nginx start` or running the binary directly in the background with `&`).
2.  **GPU Access**: Typically, containers are isolated from physical hardware. However, using tools like the **NVIDIA Container Toolkit**, the host's GPU drivers can be safely mapped inside your container, giving you near-native GPU speed for AI and Deep Learning tasks.

---

## 3. Linux Filesystem Directory Tree Hierarchy (10 mins)

Unlike Windows, which uses drive letters like `C:` and `D:`, Linux uses a single unified directory tree starting from the **Root Directory (`/`)**. Everything on Linux is a file—even hardware devices!

| Directory | Name / Purpose | Summary Description |
| :--- | :--- | :--- |
| `/` | **Root** | The parent directory of the entire filesystem. Every single path starts here. |
| `/bin` | **User Binaries** | Contains essential command-line binaries (e.g., `ls`, `cp`, `mv`, `rm`). |
| `/home` | **Home Directories** | Personal storage for users (e.g., `/home/intern/` is where your personal files go). |
| `/etc` | **Etcetera / Config** | Stores system configuration files (e.g., network settings, user lists). |
| `/var` | **Variable Data** | Files that change dynamically, like log files (`/var/log`) and database storage. |
| `/tmp` | **Temporary Files** | Temporary files created by applications. Often deleted when the system reboots. |
| `/dev` | **Devices** | Virtual files representing hardware devices (e.g., `/dev/nvidia0` for your GPU). |
| `/proc` | **Process Info** | A virtual filesystem containing information about running processes and CPU/RAM. |

---

## 4. Ownership, Groups, and Permissions (15 mins)

Linux is a multi-user operating system. Security is enforced through **File Ownership** and **Permissions**.

### User, Group, and Others
Every file and directory has:
1.  **Owner (u)**: The user who created the file (or was assigned ownership).
2.  **Group (g)**: A collection of users who share access to the file.
3.  **Others (o)**: Everyone else on the system.

### The Permission Bits
Permissions are represented by three actions:
*   **Read (r)**: Read file contents / List directory files. (Value = **4**)
*   **Write (w)**: Edit/delete files / Create/delete files in directories. (Value = **2**)
*   **Execute (x)**: Run files as programs / Enter/search directories. (Value = **1**)

```mermaid
graph TD
    Perms["Permission String: - r w x r - x r - -"]

    Owner["Owner (u) <br> rwx = 4+2+1 = 7"]
    Group["Group (g) <br> r-x = 4+0+1 = 5"]
    Others["Others (o) <br> r-- = 4+0+0 = 4"]

    Perms --> Owner
    Perms --> Group
    Perms --> Others

    Octal["Octal Form: 754"]
    Owner --> Octal
    Group --> Octal
    Others --> Octal
```

### Modifying Permissions & Ownership

*   **`chmod`** (Change Mode): Modify who can read, write, or execute a file/directory.
    *   **Numeric Mode (Octal)**:
        *   `chmod 755 script.sh` (Owner: `rwx` [7], Group: `r-x` [5], Others: `r-x` [5]). Ideal for executables.
        *   `chmod 644 file.txt` (Owner: `rw-` [6], Group: `r--` [4], Others: `r--` [4]). Ideal for standard documents.
        *   `chmod 600 private.key` (Owner: `rw-` [6], Group/Others: `---` [0]). Ideal for sensitive keys/secrets.
    *   **Symbolic Mode**:
        *   `chmod +x script.sh` (Adds execute permission for all).
        *   `chmod u+x script.sh` (Adds execute permission for **owner** only).
        *   `chmod g-w document.txt` (Removes write permission for the **group**).
*   **`chown`** (Change Owner): Modify file/directory owner and group.
    *   `chown intern file.txt` (Changes owner to `intern`).
    *   `chown intern:internship_group file.txt` (Changes owner to `intern` and group to `internship_group`).
    *   `chown -R intern:internship_group /home/intern/project` (Recursively changes owner and group for the directory and everything inside it).

---

## 5. Day-to-Day Command Reference (15 mins)

Here are the essential commands you will use daily in your development environment, complete with real-world developer workflows.

### 5.1. Navigation & Information
*   **`pwd`** (Print Working Directory): Shows your current path.
    ```bash
    pwd
    ```
*   **`ls`** (List): Lists files and folders.
    *   `ls -l`: Long format (shows permissions, owner, size, date).
    *   `ls -a`: Shows hidden files (files starting with a dot `.`).
    *   `ls -lh`: Long format with human-readable file sizes (KB, MB, GB).
    ```bash
    ls -lah
    ```
*   **`cd`** (Change Directory): Moves you to another folder.
    ```bash
    cd /home/intern/projects
    cd ..
    ```
*   **`file`** (File Type): Tells you what kind of file it is.
    ```bash
    file script.sh
    ```

> 💡 **Real-world Workflow Example: "Orientation Check"**
> When you first log into a container via ssh or terminal, you want to know where you are, what's inside, and identify hidden config files (like `.bashrc`):
> ```bash
> pwd                   # 1. Check your current folder
> ls -lah               # 2. View all files (including hidden ones) with human-readable sizes
> file some_unknown_file # 3. Determine if the file is a text script, a binary, or directory
> ```

---

### 5.2. File & Directory Operations
*   **`mkdir`** (Make Directory): Creates a new folder.
    ```bash
    mkdir my_project
    ```
*   **`touch`** (Create File): Creates an empty file.
    ```bash
    touch notes.txt
    ```
*   **`cp`** (Copy): Copies files or directories. (Use `-r` to copy folders recursively).
    ```bash
    cp source.txt backup.txt
    cp -r my_project backup_project
    ```
*   **`mv`** (Move/Rename): Moves or renames files or directories.
    ```bash
    mv old_name.txt new_name.txt
    mv notes.txt my_project/
    ```
*   **`rm`** (Remove): Deletes files.
    *   *Warning*: Linux does not have a trash bin. Deleting is permanent!
    *   `rm -r`: Deletes a directory and its contents recursively.
    *   `rm -f`: Force deletes without prompting.
    ```bash
    rm old_file.txt
    rm -rf temporary_directory
    ```
*   **`cat`** (Concatenate): Prints the entire contents of a file to the screen.
    ```bash
    cat configuration.conf
    ```
*   **`less`** (Page Viewer): View file contents page-by-page. (Press `q` to exit, `/` to search).
    ```bash
    less long_logfile.log
    ```

> 💡 **Real-world Workflow Example: "Setting up a Project Structure"**
> Setting up a directory for your Python script, copying a template, renaming it, inspecting it, and cleaning up a temporary directory:
> ```bash
> mkdir src                     # 1. Create source folder
> touch src/app.py              # 2. Initialize a blank python file
> cp src/app.py src/backup.py   # 3. Create a backup copy of app.py
> mv src/backup.py ./old_app.py # 4. Move and rename the backup to the parent directory
> cat src/app.py                # 5. Check contents of app.py (it's empty!)
> rm old_app.py                 # 6. Delete the unneeded file permanently
> ```

---

### 5.3. File Editing in the Terminal
*   **`nano`** (Simple Text Editor): A beginner-friendly terminal text editor.
    *   To open/create: `nano file.txt`
    *   To save: Press `Ctrl + O`, then `Enter`.
    *   To exit: Press `Ctrl + X`.
*   **`vi` / `vim`** (Advanced Text Editor): Installed on almost all Linux machines. It operates in "modes":
    *   To open: `vi file.txt`
    *   **Command Mode** (default): You can navigate and run commands.
    *   **Insert Mode**: Press `i` to enter this mode and type text. Press `Esc` to return to Command Mode.
    *   **Save and Exit**: In Command Mode, type `:wq` and press `Enter`.
    *   **Exit without Saving**: In Command Mode, type `:q!` and press `Enter`.

> 💡 **Real-world Workflow Example: "Quick Code Hotfix"**
> Modifying a configuration file on a server where you only have terminal access:
> ```bash
> nano config.yaml  # 1. Open config.yaml in nano
> # [Make your edits inside the interactive interface]
> # 2. Save and Exit: Ctrl+O, Enter, then Ctrl+X
> ```

---

### 5.4. Searching & Filtering
*   **`grep`** (Global Regular Expression Print): Searches for text inside files.
    ```bash
    grep "error" /var/log/syslog
    ```
*   **`find`** (Find Files): Searches for files in the directory tree.
    ```bash
    find /home/intern -name "*.py"
    ```

> 💡 **Real-world Workflow Example: "Locating Logs and Scripts"**
> Finding a script you wrote somewhere in your home directory and searching its contents for a specific URL or API endpoint:
> ```bash
> find . -name "*.py"                   # 1. Find all Python files in the current folder & subfolders
> grep "localhost:5000" src/api_test.py  # 2. Search for local server URLs inside that file
> ```

---

### 5.5. Environment Variables & PATH
*   **`echo`**: Prints text or variable values.
    ```bash
    echo "Hello World"
    echo $PATH
    ```
*   **`export`**: Sets environment variables that persist for the shell session.
    ```bash
    export CUDA_VISIBLE_DEVICES=0
    ```
*   **`env` / `printenv`**: Lists all active environment variables.
    ```bash
    printenv | grep CUDA
    ```

> 💡 **Real-world Workflow Example: "Configuring a GPU Application"**
> Telling PyTorch/Tensorflow to only see the first GPU of your machine, and verifying that the system updated the variable:
> ```bash
> export CUDA_VISIBLE_DEVICES=0 # 1. Restrict app visibility to GPU ID 0
> printenv | grep CUDA          # 2. Verify that CUDA variables are correctly set
> ```

---

### 5.6. Resource & Process Monitoring
*   **`ps`** (Process Status): Lists currently running processes.
    *   `ps aux`: Lists every process running on the system.
    ```bash
    ps aux | grep python
    ```
*   **`top` / `htop`** (Table of Processes): Interactive real-time process monitoring. Shows CPU, RAM usage, and active tasks. (Press `q` to exit).
    ```bash
    htop
    ```
*   **`df`** (Disk Free): Shows remaining disk space.
    ```bash
    df -h
    ```
*   **`du`** (Disk Usage): Shows the size of a specific directory and its contents.
    ```bash
    du -sh /home/intern/projects
    ```

> 💡 **Real-world Workflow Example: "Finding and Terminating a Stuck Process"**
> You ran a Python training script, but it is taking too much RAM or is stuck in an infinite loop. You need to identify its process ID (PID) and terminate it:
> ```bash
> htop                      # 1. Visually check if CPU/RAM is pegged at 100% (press q to quit)
> ps aux | grep python      # 2. List all python processes to find the PID (e.g. PID 12345)
> kill -9 12345             # 3. Force-kill the process using its PID
> ```

---

### 5.7. Networking & Connection Checks
*   **`ss` / `netstat`** (Socket Statistics): Shows active network connections, routing tables, and interface statistics. (Helpful for checking which ports are open).
    ```bash
    ss -tulpn
    ```
*   **`ping`**: Sends packets to test if a host is reachable.
    ```bash
    ping google.com
    ```
*   **`curl` / `wget`**: Downloads files or interacts with web services directly from the CLI.
    ```bash
    curl -I https://www.google.com
    wget https://repo.download.com/package.tar.gz
    ```

> 💡 **Real-world Workflow Example: "Debugging a Local Web API"**
> You started a local FastAPI server inside your container. You want to make sure it is successfully running and listening on port 8000:
> ```bash
> ss -tulpn | grep 8000       # 1. Confirm port 8000 is listening
> curl http://localhost:8000/ # 2. Make an HTTP request to verify the server responds
> ```

---

### 5.8. Package Management
*   **`apt` / `apt-get`** (Advanced Package Tool): Installs, updates, and removes packages in Debian/Ubuntu environments (standard for containers).
    ```bash
    apt-get update          # Updates package index list
    apt-get install -y tmux # Installs a terminal multiplexer package
    ```

> 💡 **Real-world Workflow Example: "Setting up custom tools inside a Container"**
> Containers often start bare-bones to save space. To install command-line tools like `git` or `htop`:
> ```bash
> apt-get update           # 1. Update the lists of packages available
> apt-get install -y htop  # 2. Install the 'htop' resource monitor
> ```

---

### 5.9. GPU Checking
*   **`nvidia-smi`** (NVIDIA System Management Interface): Shows GPU models, utilization, memory consumption, and active GPU-accelerated processes.
    ```bash
    nvidia-smi
    ```

> 💡 **Real-world Workflow Example: "Monitoring GPU Deep Learning Runs"**
> When running PyTorch model training, you want to track memory usage (VRAM) in real-time to avoid "Out of Memory" (OOM) crashes:
> ```bash
> watch -n 1 nvidia-smi # Refresh and display GPU stats every 1 second (Ctrl+C to stop)
> ```

