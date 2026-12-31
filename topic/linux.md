# Linux Tag Taxonomy

Tag taxonomy for Linux, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::linux` — all Linux knowledge lives under this single root.
Search with `tag:topic::linux*` to find every card in the ecosystem.

**Scope:** The whole Linux ecosystem for a professional system administrator, in four layers: the OS itself (boot,
kernel, packages, filesystems, storage, devices, users and permissions, processes, systemd, logging, scheduling,
networking, network services, web servers and proxies, security, virtualization, HA, performance, backup and
recovery); the command toolbox, every CLI tool from `cat` to `tcpdump`; the shell environment; and the bash scripting
language under `topic::linux::script::*`. Pipeline and toolbox commands each get their own subtree directly under the
root (`topic::linux::grep`, `topic::linux::rsync`, `topic::linux::jq`), while system facilities such as partitioners,
user management, firewalls, and package managers stay inside their domain subtree (`storage::fdisk`,
`user::useradd`, `sec::firewall::iptables`, `pkg::apt`). The former bash, web-server/proxy, OpenSSL, ssh-keygen, and
per-tool files (grep, sed, awk, tr, wc, curl, jq, yq, tmux, vim, systemctl, journalctl, HTTPie) live here in full. A
tool's everyday importance bounds its card count: core commands get full model-to-recipe coverage including
`bloom::apply` scenarios, regular ones their distinguishing flags and a recipe or two, rare ones often a
single "what is it, when do I reach for it, what is the classic equivalent" card. Cron expression syntax across every
scheduler — Vixie/cronie, POSIX, Quartz, Spring `@Scheduled`, Kubernetes `CronJob`, AWS EventBridge, GitHub Actions,
node-cron, compared with systemd timers — lives under `topic::linux::cron::*`, beside the crontab, anacron, and `at`
tooling.

**Depth rule:** don't go deeper than four levels below `topic::` — `topic::linux::grep::flag::quiet` is the maximum.
Most knowledge sits at three levels; mint a fourth level only inside a group tag (`::flag::`, `::sub::`,
`::recipe::`) whose comment shows the intended leaf pattern. The cron expression areas under `linux::cron::*`
(`model`, `field`, `value`, `sec`, `char`, `ext`, `domdow`, `names`, `macro`, `file`, `env`, `tz`, `impl`, `recipe`,
`pitfall`, `debug`) are such groups: `topic::linux::cron::<area>::<leaf>`.

**Related files:**

- `docker.md`, `podman.md` — `topic::docker::*`, `topic::podman::*` own engine-specific detail behind `cont::*`;
  this file owns the engine-neutral layer (namespaces, cgroups, OCI image and runtime specs, rootless user namespaces)
- `regex.md` — `topic::regex::*` owns regex theory; the grep, sed, and awk subtrees hold only tool-specific regex
  behavior
- `http.md` — `topic::http::*` owns protocol-level HTTP behind `curl`, `httpie`, and `proxy`
- `http.md` — `topic::http::tls::*` owns PKI and TLS background behind `openssl::*` and `sec::pki::*`
- `kubernetes.md` — `topic::k8s::workloads::cronjob` owns the CronJob resource (`concurrencyPolicy`,
  `startingDeadlineSeconds`, `spec.timeZone`); this file keeps the schedule expression syntax under `cron::impl::*`
- `aws.md` — `topic::aws::eventbridge` owns event buses, rules, and targets; this file keeps the `cron(...)` and
  `rate(...)` schedule expression syntax under `cron::impl::*`
- `python.md` — `topic::python::scheduling::*` owns scheduling from Python (APScheduler, `schedule`); this file keeps
  cron expression syntax and crontab behavior under `cron::*` and `crontab::*`

---

## Table of Contents

- [Mental Model](#mental-model)
- [System Architecture and Boot](#system-architecture-and-boot)
- [Kernel and Modules](#kernel-and-modules)
- [Package Management](#package-management)
- [Filesystem Hierarchy and Mounting](#filesystem-hierarchy-and-mounting)
- [Storage Management](#storage-management)
- [Hardware and Devices](#hardware-and-devices)
- [Users, Groups, and Permissions](#users-groups-and-permissions)
- [Process Concepts](#process-concepts)
- [systemd and System Services](#systemd-and-system-services)
- [systemctl](#systemctl)
- [Logging](#logging)
- [journalctl](#journalctl)
- [Task Scheduling — cron, crontab, at, systemd timers](#task-scheduling--cron-crontab-at-systemd-timers)
- [Cron Expressions — Model and Fields](#cron-expressions--model-and-fields)
- [Cron Expressions — Operators, DoM/DoW, Names, Macros](#cron-expressions--operators-domdow-names-macros)
- [Cron — Crontab Files, Environment, Timezones](#cron--crontab-files-environment-timezones)
- [Cron — Dialects and Implementations](#cron--dialects-and-implementations)
- [Cron — Recipes, Pitfalls, Debugging](#cron--recipes-pitfalls-debugging)
- [Networking Fundamentals](#networking-fundamentals)
- [Network Services](#network-services)
- [Web Servers and Proxies — Nginx, HAProxy, Envoy, Traefik](#web-servers-and-proxies)
- [Security and Hardening](#security-and-hardening)
- [Virtualization and Containers](#virtualization-and-containers)
- [High Availability and Clustering](#high-availability-and-clustering)
- [Performance and Troubleshooting](#performance-and-troubleshooting)
- [Backup and Recovery](#backup-and-recovery)
- [Viewing and Paging — cat, less, bat, head, tail, tree, ls, eza](#viewing-and-paging)
- [Searching — find, fd, locate, ripgrep, ag, ack](#searching)
- [grep](#grep)
- [Text Processing — cut, paste, column, tee, printf, sort, uniq, comm, diff, delta, shuf, seq](#text-processing)
- [sed](#sed)
- [awk](#awk)
- [tr](#tr)
- [wc](#wc)
- [Files and Paths — cp, mv, rm, mkdir, ln, touch, chmod, chown, stat, file, du, df, ncdu, basename, dirname, realpath, which, type](#files-and-paths)
- [Archives and Compression — tar, gzip, zstd, xz, zip, unzip](#archives-and-compression)
- [Processes and Jobs — ps, top, htop, btop, free, kill, pkill, killall, pgrep, lsof, fuser, strace, ltrace, time, nice, renice, ionice, watch, job control](#processes-and-jobs)
- [Terminal Multiplexers — screen](#terminal-multiplexers)
- [tmux](#tmux)
- [Pipeline Composition — xargs, parallel](#pipeline-composition)
- [Networking Tools — wget, ssh, scp, rsync, dig, host, ping, traceroute, mtr, ss, nc, tcpdump](#networking-tools)
- [curl](#curl)
- [HTTPie](#httpie)
- [ssh-keygen — keys, certificates, known_hosts](#ssh-keygen)
- [OpenSSL — keys, certificates, TLS debugging](#openssl)
- [Structured Data — miller, csvkit](#structured-data)
- [jq](#jq)
- [yq](#yq)
- [Discovery and Help — fzf, zoxide, tldr, man, info, cheat, navi](#discovery-and-help)
- [Editors — emacs](#editors)
- [vim](#vim)
- [Environment and Small Utilities — env, export, printenv, read, mktemp, date, sleep, timeout, envsubst, expect, getconf, base64](#environment-and-small-utilities)
- [Binary Inspection — xxd, od, hexdump](#binary-inspection)
- [Script Development Tooling — shellcheck, shfmt, bashdb, kcov, hyperfine](#script-development-tooling)
- [Shell Environment](#shell-environment)
- [Shell Scripting — the bash language](#shell-scripting)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model

```
topic::linux::model::philosophy           # Unix philosophy: do one thing well, text streams as universal interface, composability
topic::linux::model::everything-is-file   # files, directories, devices, sockets, pipes — all accessed via the same syscalls (open/read/write)
topic::linux::model::kernel-vs-userspace  # kernel space (ring 0) vs user space (ring 3); syscalls cross the boundary
topic::linux::model::distro-families      # Debian (apt/dpkg), Red Hat (rpm/dnf), Arch (pacman), Alpine (apk/musl) — what differs and what doesn't
topic::linux::model::os-release           # /etc/os-release — NAME, VERSION_ID, ID, ID_LIKE identify the distro; older: /etc/*release*, lsb_release -a
topic::linux::model::posix-vs-linux       # POSIX standard vs Linux-specific extensions (epoll, cgroups, namespaces, /proc, /sys)
topic::linux::model::fhs                  # Filesystem Hierarchy Standard — where things live and why
topic::linux::model::paths                # absolute (/…) vs relative paths; . current dir, .. parent, ~ home, ~user another home; names starting with . are hidden
topic::linux::model::process-tree         # every process has a parent except PID 1; PID 1 (init/systemd) reaps orphans
topic::linux::model::syscall-interface    # syscalls are the stable kernel ABI; glibc wraps most into C functions
topic::linux::model::pipes-composition    # cmd1 | cmd2 — stdout→stdin chaining is THE Linux power tool; each command is a filter
topic::linux::model::gnu-vs-bsd-tools     # GNU coreutils (Linux) vs BSD userland (macOS) — flags differ; portability hazard in scripts
topic::linux::model::history              # Unix (Bell Labs, 1969) → GNU (Stallman, 1983, "GNU's Not Unix") → Linux kernel (Torvalds, 1991); Unix-like, not Unix code
topic::linux::model::os-layers            # kernel drives the hardware and schedules tasks (preemptive multitasking); the shell reads commands for it
topic::linux::model::distros              # notable distros: Debian (Ubuntu, Raspberry Pi OS), RHEL (CentOS, Rocky, Alma; Fedora feeds it); server vs desktop
topic::linux::model::foss::terms          # free software vs open source; FOSS, FLOSS, OSS; "free as in freedom", not price
topic::linux::model::foss::freedoms       # Stallman's four freedoms: run, study, share, improve (modify and share the changes)
topic::linux::model::foss::licenses       # GPL (copyleft), LGPL (linking), AGPL (network use), FDL (docs), BSD/MIT (permissive), Creative Commons (non-code)
topic::linux::model::foss::orgs           # FSF (Stallman; free software, GPL) and OSI (Open Source Definition; approves open-source licences)
topic::linux::model::desktop-envs         # desktop environments: GNOME, KDE Plasma (lighter: Xfce, Cinnamon, MATE); on X11 or Wayland
topic::linux::model::server-stacks        # LAMP = Linux, Apache, MySQL/MariaDB, PHP; open-source databases: MariaDB (MySQL fork), PostgreSQL
```

---

## System Architecture and Boot

```
topic::linux::boot::bios-vs-uefi          # legacy BIOS (MBR, INT 13h) vs UEFI (GPT, EFI System Partition, Secure Boot)
topic::linux::boot::mbr                   # MBR layout: 446-byte boot code + 64-byte partition table + 2-byte signature; 4 primary partitions
topic::linux::boot::gpt                   # GPT: GUID partition table, redundant headers, no 4-partition limit, required for >2TB disks
topic::linux::boot::efi-system-partition  # ESP (FAT32, /boot/efi), holds bootloader binaries; efibootmgr manages EFI variables
topic::linux::boot::secure-boot           # Secure Boot, signed bootloader chain (shim → grub → kernel); MOK enrollment for custom keys
topic::linux::boot::bootloader-stages     # firmware → bootloader (GRUB) → kernel + initramfs → init/systemd → targets/runlevels
topic::linux::boot::grub2                 # GRUB2 config (/etc/default/grub, /etc/grub.d/, update-grub / grub2-mkconfig), grub.cfg generation
topic::linux::boot::grub-rescue           # GRUB rescue prompt: ls, set root=, linux, initrd, boot — recover unbootable system
topic::linux::boot::kernel-cmdline        # kernel command line: root=, ro/rw, init=, single, quiet, splash, nomodeset, systemd.unit=
topic::linux::boot::initramfs             # initial ramdisk: drivers for root fs before pivot_root; mkinitcpio / dracut / update-initramfs
topic::linux::boot::sysv-init             # legacy SysV init: /etc/inittab, /etc/init.d/ scripts, runlevels 0–6, /etc/rc?.d/ symlinks
topic::linux::boot::runlevels             # 0 halt, 1 single, 2 multi-user no net (Debian)/3 (RH), 3 multi-user, 5 graphical, 6 reboot
topic::linux::boot::systemd-targets       # systemd targets replace runlevels: multi-user.target (3), graphical.target (5), rescue.target (1)
topic::linux::boot::switching-targets     # systemctl isolate <target>; systemctl get-default / set-default
topic::linux::boot::dmesg                 # dmesg / journalctl -k — kernel ring buffer; trace boot-time hardware detection and errors
topic::linux::boot::systemd-analyze       # systemd-analyze blame / critical-chain / plot — diagnose slow boot
topic::linux::shutdown::concepts          # shutdown — orderly halt/reboot: warns logged-in users, blocks new logins, then signals init; modern shutdown wraps systemctl (see systemctl::power::*)
topic::linux::shutdown::time              # TIME arg: now (= +0), +m minutes, or hh:mm absolute wall-clock; a bare shutdown implies +1 minute
topic::linux::shutdown::action            # -r reboot, -h halt/power-off, -H halt, -P poweroff; shutdown -r now = reboot immediately
topic::linux::shutdown::cancel            # shutdown -c — cancel a pending scheduled shutdown; optional trailing wall message to logged-in users
```

---

## Kernel and Modules

```
topic::linux::kernel::versioning          # X.Y.Z[-extra]: major.minor.patch — uname -r; LTS vs mainline
topic::linux::kernel::uname               # uname -a (all), -r (kernel release), -m (machine), -s (sysname)
topic::linux::kernel::sources             # /usr/src/linux, kernel.org, vanilla vs distro-patched
topic::linux::kernel::config              # .config, make menuconfig / oldconfig / defconfig; /proc/config.gz on some kernels
topic::linux::kernel::compile             # make -j$(nproc) && make modules_install && make install — full build workflow
topic::linux::kernel::lsmod               # lsmod — list loaded modules with size and dependent modules
topic::linux::kernel::modinfo             # modinfo <module> — version, author, parameters, dependencies
topic::linux::kernel::modprobe            # modprobe / modprobe -r — load/unload module with dependency resolution; modules.dep
topic::linux::kernel::insmod-rmmod        # insmod / rmmod — load/unload single module file; no dependency handling (use modprobe)
topic::linux::kernel::depmod              # depmod -a — rebuild /lib/modules/$(uname -r)/modules.dep after adding modules
topic::linux::kernel::modules-conf        # /etc/modules-load.d/*.conf (autoload), /etc/modprobe.d/*.conf (options, blacklist)
topic::linux::kernel::blacklist           # blacklist <module> in /etc/modprobe.d/blacklist.conf — prevent autoload
topic::linux::kernel::sysctl              # sysctl -a / -w / -p; /etc/sysctl.conf, /etc/sysctl.d/*.conf — runtime kernel params
topic::linux::kernel::proc-fs             # /proc — process and kernel info as files; /proc/PID/, /proc/cpuinfo, /proc/meminfo, /proc/sys/
topic::linux::kernel::sys-fs              # /sys (sysfs) — kernel/device tree as files; /sys/class/, /sys/devices/, /sys/module/
topic::linux::kernel::dkms                # DKMS — Dynamic Kernel Module Support; auto-rebuild out-of-tree modules on kernel upgrade
```

---

## Package Management

```
topic::linux::pkg::dpkg                   # dpkg -i / -r / -P / -l / -L / -s / -S — low-level Debian package manager
topic::linux::pkg::apt                    # apt update / upgrade / install / remove / purge / search / show — high-level Debian
topic::linux::pkg::apt-sources            # /etc/apt/sources.list, /etc/apt/sources.list.d/; deb http://... distro component
topic::linux::pkg::apt-pinning            # /etc/apt/preferences — package pinning: Pin-Priority controls candidate selection
topic::linux::pkg::deb-format             # .deb structure: ar archive of control.tar.gz + data.tar.gz + debian-binary
topic::linux::pkg::rpm                    # rpm -i / -U / -F / -e / -q / -qa / -ql / -qf / -V — low-level RPM commands
topic::linux::pkg::yum-dnf                # yum/dnf install / remove / update / search / info / provides / history; modules in DNF
topic::linux::pkg::dnf-repos              # /etc/yum.repos.d/*.repo — [repoid] name, baseurl, enabled, gpgcheck, gpgkey
topic::linux::pkg::rpm-format             # .rpm: cpio archive + header; rpm2cpio file.rpm | cpio -idmv to extract
topic::linux::pkg::pacman                 # Arch: pacman -S / -R / -Syu / -Q / -Ss; AUR via yay/paru; /etc/pacman.conf
topic::linux::pkg::zypper                 # SUSE: zypper install / remove / update / search; zypper repos / addrepo
topic::linux::pkg::apk                    # Alpine: apk add / del / update / upgrade / info; /etc/apk/repositories
topic::linux::pkg::package-signing        # GPG signatures on packages; trusted keyrings; gpgcheck=1 in repos; rpm --import
topic::linux::pkg::snap                   # snap install / remove / refresh; confinement (strict/classic/devmode); per-snap cgroups
topic::linux::pkg::flatpak                # flatpak install / remote-add flathub; sandboxed apps; runtimes and extensions
topic::linux::pkg::appimage               # AppImage: single executable, no install; chmod +x and run
topic::linux::pkg::source-install         # ./configure && make && make install — DESTDIR for packaging; checkinstall for tracking
topic::linux::pkg::dependency-hell        # circular/conflicting dependencies; apt --fix-broken, dnf distro-sync, rpm --nodeps (avoid)
```

---

## Filesystem Hierarchy and Mounting

```
topic::linux::fhs::root                   # / root, /bin, /sbin, /usr, /var, /etc, /tmp, /home, /opt, /srv, /boot, /lib, /lib64
topic::linux::fhs::usr-merge              # modern distros: /bin, /sbin, /lib are symlinks to /usr/bin, /usr/sbin, /usr/lib (UsrMove)
topic::linux::fhs::var                    # /var/log, /var/spool, /var/lib, /var/cache, /var/tmp — variable runtime data
topic::linux::fhs::usr-share              # /usr/share — architecture-independent data: /usr/share/doc package docs, /usr/share/man manual pages
topic::linux::fhs::usr-local              # /usr/local/{bin,sbin} — software installed locally outside the package manager; ~/bin and ~/.local/bin hold one user's own programs
topic::linux::fhs::run                    # /run — runtime data (PID files, sockets) since boot, a tmpfs emptied at each boot; replaces /var/run
topic::linux::fhs::etc                    # /etc — host-specific system configuration; never executables
topic::linux::fhs::tmp-vs-var-tmp         # /tmp cleared on reboot (tmpfs by default on systemd); /var/tmp persists across reboots
topic::linux::fhs::proc-sys-dev           # /proc kernel/process info, /sys device tree, /dev device nodes — all virtual filesystems
topic::linux::mount::mount-umount         # mount -t <fstype> -o <opts> <device> <mountpoint>; umount /path; mount with no args = list
topic::linux::mount::fstab                # /etc/fstab: device fs type opts dump pass — boot-time mount table
topic::linux::mount::fstab-uuid           # use UUID= or LABEL= in /etc/fstab — survive device renames (sda → sdb)
topic::linux::mount::mount-options        # ro/rw, noexec, nosuid, nodev, noatime, relatime, discard, defaults, user, auto/noauto
topic::linux::mount::bind-mount           # mount --bind src dst — same filesystem visible at second path; --rbind for recursive
topic::linux::mount::loop-mount           # mount -o loop disk.img /mnt — mount file as block device via /dev/loopN
topic::linux::mount::tmpfs                # mount -t tmpfs -o size=512m tmpfs /mnt — in-memory filesystem; /run, /tmp commonly tmpfs
topic::linux::mount::lazy-umount          # umount -l / -f — lazy (detach on last close) and force (NFS); when normal umount busy
topic::linux::mount::findmnt              # findmnt — show mounted filesystems as tree; -l list; -t filter by type
topic::linux::mount::lsof-busy            # umount: target is busy → use `lsof +D /mnt` or `fuser -mv /mnt` to find culprit
topic::linux::mount::namespaces           # mount namespaces (CLONE_NEWNS) — containers see private mount tree; underlies Docker
topic::linux::fs::fhs                     # filesystem layout at a glance — which top-level directory holds what; detail under fhs::*
topic::linux::fs::ext4                    # ext4 — extents, journaling (ordered/writeback/journal), inode-based; tune2fs, e2fsck
topic::linux::fs::xfs                     # xfs — high-performance, scalable, online resize (grow only), default on RHEL 7+
topic::linux::fs::btrfs                   # btrfs — copy-on-write, snapshots, subvolumes, RAID, online dedup; btrfs subvolume / snapshot
topic::linux::fs::zfs                     # ZFS (on Linux via OpenZFS): pools, datasets, snapshots, send/recv, ARC, compression
topic::linux::fs::vfat-exfat              # FAT32 (max file 4GB, max vol 2TB), exFAT (modern, no journaling); for cross-OS USB
topic::linux::fs::ntfs                    # NTFS — ntfs-3g for read/write; new in-kernel ntfs3 (5.15+) faster but newer
topic::linux::fs::tools-mkfs              # mkfs.ext4 / mkfs.xfs / mkfs.btrfs / mkfs.vfat — create filesystem on partition
topic::linux::fs::fsck                    # fsck / fsck.ext4 — check and repair; only on unmounted filesystems; pass field in fstab
topic::linux::fs::tune2fs                 # tune2fs -L label / -m reserved% / -j (add journal) — modify ext2/3/4 params
topic::linux::fs::quota                   # quotaon, edquota, repquota — per-user/per-group disk quotas; usrquota/grpquota mount opts
topic::linux::fs::resize                  # resize2fs (ext), xfs_growfs (xfs, online only), btrfs filesystem resize — grow after LVM extend
topic::linux::fs::links                   # ln (hard link, same inode, same FS only); ln -s (symlink, separate inode, can cross FS)
topic::linux::fs::inode                   # inode = file metadata + block pointers; df -i shows inode usage; can run out before space
```

---

## Storage Management

```
topic::linux::storage::lsblk              # lsblk — tree of block devices; -f shows filesystems; -o NAME,SIZE,FSTYPE,MOUNTPOINT
topic::linux::storage::blkid              # blkid — show UUID, LABEL, TYPE for block devices; reads filesystem superblock
topic::linux::storage::fdisk              # fdisk /dev/sda — MBR/GPT partition editor (interactive); m for help; w to write
topic::linux::storage::parted             # parted — non-interactive GPT-aware partitioner; mklabel gpt, mkpart, print
topic::linux::storage::gdisk              # gdisk — GPT-only partition editor; supports converting MBR→GPT (z to wipe MBR)
topic::linux::storage::wipefs             # wipefs -a /dev/sda — erase filesystem/partition signatures (use carefully!)
topic::linux::storage::dd                 # dd if=/dev/sda of=disk.img bs=4M status=progress — block-level copy; can destroy data
topic::linux::storage::partprobe          # partprobe / partx -u — re-read partition table without reboot
topic::linux::storage::swap               # mkswap /dev/sdX, swapon /dev/sdX, swapon --show, /etc/fstab; swappiness sysctl
topic::linux::storage::swapfile           # fallocate -l 2G + chmod 600 + mkswap + swapon — file-backed swap (no btrfs CoW issues)
topic::linux::storage::lvm::concepts      # PV → VG → LV — physical volumes pool into volume groups, allocate logical volumes
topic::linux::storage::lvm::pv            # pvcreate /dev/sdb1, pvdisplay, pvs, pvremove — initialise/inspect physical volumes
topic::linux::storage::lvm::vg            # vgcreate name pv..., vgextend, vgreduce, vgdisplay, vgs — manage volume groups
topic::linux::storage::lvm::lv            # lvcreate -L 10G -n name vg, lvextend / lvreduce, lvdisplay, lvs — logical volumes
topic::linux::storage::lvm::extend        # lvextend -L +5G /dev/vg/lv && resize2fs /dev/vg/lv (or xfs_growfs /mnt) — grow LV + FS
topic::linux::storage::lvm::snapshots     # lvcreate -s -L 1G -n snap /dev/vg/lv — COW snapshot for backup; merge with lvconvert --merge
topic::linux::storage::lvm::thin          # thin-provisioning: lvcreate --type thin-pool, then -V virtual-size — overcommit space
topic::linux::storage::raid::levels       # RAID 0 (stripe, no redundancy), 1 (mirror), 5 (parity, lose 1), 6 (lose 2), 10 (stripe of mirrors)
topic::linux::storage::raid::mdadm        # mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/sd{a,b}1 — create md array
topic::linux::storage::raid::status       # cat /proc/mdstat — array state; mdadm --detail /dev/md0; --examine on member disk
topic::linux::storage::raid::replace      # mdadm --manage /dev/md0 --fail /dev/sdX --remove /dev/sdX --add /dev/sdY — swap disk
topic::linux::storage::iscsi::target      # iSCSI target (server): targetcli, /etc/target/saveconfig.json; LIO kernel target
topic::linux::storage::iscsi::initiator   # iSCSI initiator (client): iscsiadm -m discovery / -m node --login; /etc/iscsi/iscsid.conf
topic::linux::storage::multipath          # multipath / multipathd — multiple paths to SAN LUN; /etc/multipath.conf; dm-mpath
topic::linux::storage::nbd                # Network Block Device — nbd-server / nbd-client; treat remote storage as block device
topic::linux::storage::smart              # smartctl -a /dev/sda — read SMART data, predict drive failure; smartd background monitor
topic::linux::storage::hdparm             # hdparm -I / -tT — drive identification and benchmark; care with -y/-Y power commands
topic::linux::storage::nvme               # nvme-cli: nvme list, nvme smart-log, nvme format — NVMe SSD management
topic::linux::storage::luks               # cryptsetup luksFormat / luksOpen / luksClose — LUKS disk encryption layer
topic::linux::storage::luks-keys          # cryptsetup luksAddKey / luksRemoveKey — manage up to 8 key slots per LUKS volume
topic::linux::storage::crypttab           # /etc/crypttab: name source key options — auto-open LUKS volumes at boot
```

---

## Hardware and Devices

```
topic::linux::hw::lspci                   # lspci -v / -k — list PCI devices; -k shows kernel driver; vendor:device IDs
topic::linux::hw::lsusb                   # lsusb -v — list USB devices; -t shows tree; combine with usb-devices
topic::linux::hw::lshw                    # lshw -short / -class disk — comprehensive hardware listing
topic::linux::hw::dmidecode               # dmidecode — DMI/SMBIOS data: motherboard, BIOS, RAM slots, CPU; needs root
topic::linux::hw::lscpu                   # lscpu — CPU architecture, cores, sockets, flags; /proc/cpuinfo for raw
topic::linux::hw::cpu-flags               # /proc/cpuinfo flags: vmx/svm (virt), aes, sse, avx, smep/smap (security)
topic::linux::hw::udev                    # udev — userspace device manager; /etc/udev/rules.d/, udevadm monitor, udevadm trigger
topic::linux::hw::udev-rules              # SUBSYSTEM=="net", ATTR{address}=="aa:bb:cc:dd:ee:ff", NAME="net0" — rule syntax
topic::linux::hw::dev-nodes               # /dev/sd? (SATA/SCSI), /dev/nvme0n1 (NVMe), /dev/vd? (virtio), /dev/tty?, /dev/null, /dev/zero
topic::linux::hw::mknod                   # mknod /dev/null c 1 3 — manually create device node (rarely needed with udev)
topic::linux::hw::firmware                # /lib/firmware/ — non-free firmware blobs; linux-firmware package; dmesg shows missing
topic::linux::hw::concepts                # PC hardware terms: IRQ (device interrupts the CPU), DMA (device ↔ RAM without CPU), ECC RAM, PCI and USB buses, HID; 32-bit = 4 GB
topic::linux::hw::units                   # binary vs decimal units: KiB = 1,024 B, kB = 1,000 B; MiB/GiB vs MB/GB (disk makers use decimal)
```

---

## Users, Groups, and Permissions

```
topic::linux::user::passwd-file           # /etc/passwd: name:x:uid:gid:gecos:home:shell — world-readable; x = shadow holds password
topic::linux::user::shadow-file           # /etc/shadow: name:hash:lastchg:min:max:warn:inactive:expire — root-only readable
topic::linux::user::group-file            # /etc/group: name:x:gid:members — supplementary group memberships listed here
topic::linux::user::gshadow               # /etc/gshadow — group passwords (rarely used) and group admins; root-only
topic::linux::user::useradd               # useradd -m -s /bin/bash -G wheel,docker name — create user with home and groups
topic::linux::user::usermod               # usermod -aG group user (APPEND!) — always use -a with -G to avoid removing existing groups
topic::linux::user::userdel               # userdel -r name — delete user AND remove home directory + mail spool
topic::linux::user::group-cmds            # groupadd [-g GID] name; groupmod -n new old (rename), -g GID; groupdel name — refused while it is a user's primary group
topic::linux::user::passwd                # passwd [user] — change password; -l lock, -u unlock, -d delete, -e expire
topic::linux::user::chage                 # chage -l user — list aging; -E expire date, -M max days, -W warn days
topic::linux::user::id-whoami             # id [user] — uid, gid, groups; whoami — effective username; groups — group memberships
topic::linux::user::who-w-last            # who / w — current sessions and activity; last / lastb — login history from wtmp/btmp
topic::linux::user::su                    # su - user — switch user with login env; su without dash keeps current env
topic::linux::user::sudo                  # sudo cmd — run as another user (default root); sudo -i interactive shell; sudo -u user cmd
topic::linux::user::sudoers               # /etc/sudoers (edit with visudo!); /etc/sudoers.d/ for drop-ins; syntax: user host=(runas) cmd
topic::linux::user::sudoers-nopasswd      # `user ALL=(ALL) NOPASSWD: ALL` — passwordless sudo; security tradeoff for automation
topic::linux::user::skel                  # /etc/skel/ — template files copied to new user homes by useradd -m
topic::linux::user::login-defs            # /etc/login.defs — defaults: UID_MIN, PASS_MAX_DAYS, ENCRYPT_METHOD, CREATE_HOME
topic::linux::user::getent                # getent passwd/group/hosts name — query NSS databases (files + LDAP/SSSD) uniformly
topic::linux::perm::octal                 # rwxrwxrwx = 777; r=4, w=2, x=1; common: 644 files, 755 dirs/exec, 600 secrets
topic::linux::perm::symbolic              # chmod u+x, g-w, o=r, a+r — symbolic mode; clearer for incremental changes
topic::linux::perm::special-bits          # SUID (4xxx: run as owner), SGID (2xxx: run as group / dirs inherit group), sticky (1xxx: only owner deletes)
topic::linux::perm::suid-find             # find / -perm -4000 — find all SUID binaries; audit regularly for security
topic::linux::perm::umask                 # umask 022 → new files 644, new dirs 755; umask 077 → owner-only; subtracted from 666/777
topic::linux::perm::acl                   # ACLs: getfacl / setfacl -m u:bob:rw,g:dev:r file — per-user/group rules beyond unix triad
topic::linux::perm::acl-default           # setfacl -d -m u:bob:rwx dir — default ACL inherited by new files in directory
topic::linux::perm::attr                  # chattr +i (immutable), +a (append-only), +s (secure delete); lsattr to view; ext-family
topic::linux::pam::concepts               # PAM — pluggable authentication; /etc/pam.d/<service>; account/auth/password/session stacks
topic::linux::pam::modules                # pam_unix, pam_ldap, pam_krb5, pam_sss, pam_winbind, pam_google_authenticator
topic::linux::pam::control-flags          # required, requisite, sufficient, optional, include — stack behavior on success/failure
topic::linux::pam::limits                 # /etc/security/limits.conf — soft/hard limits: nofile, nproc, memlock, stack — pam_limits
topic::linux::nsswitch                    # /etc/nsswitch.conf — order of lookup sources: files, ldap, sss, dns, nis for passwd/group/hosts/etc.
```

`chmod` and `chown` as day-to-day commands live in
[Files and Paths](#files-and-paths); the permission *model* lives here.

---

## Process Concepts

The process *model*. The process *tools* (`ps`, `top`, `kill`, `pgrep`,
`lsof`, `strace`, …) live in [Processes and Jobs](#processes-and-jobs).

```
topic::linux::proc::signals               # SIGTERM (15, polite), SIGKILL (9, force), SIGHUP (1, reload), SIGINT (2, Ctrl-C), SIGSTOP, SIGCONT
topic::linux::proc::states                # process states: R running, S sleeping, D uninterruptible (I/O), Z zombie, T stopped
topic::linux::proc::orphan-zombie         # orphan: parent died, adopted by PID 1; zombie: exited but parent didn't reap (defunct in ps)
topic::linux::proc::fork-exec             # fork() clones the process, exec() replaces its image — how every command starts
topic::linux::proc::sessions-pgroups      # sessions and process groups — what a terminal hangup (SIGHUP) propagates to; setsid
topic::linux::proc::pidof                 # pidof name — PID of named process (exact name match, not regex)
topic::linux::proc::pstree                # pstree -p — process tree with PIDs; visualize parent-child relationships
topic::linux::proc::proc-pid              # /proc/PID/: cmdline, environ, status, fd/, maps, limits, cgroup — per-process info
topic::linux::proc::cgroups-v1-v2         # cgroups v1: per-controller hierarchies; v2: unified hierarchy (default on modern distros)
topic::linux::proc::systemd-cgls          # systemd-cgls — process tree organized by cgroup/slice/scope/service
topic::linux::proc::systemd-cgtop         # systemd-cgtop — top-like view of CPU/memory/IO by cgroup
topic::linux::proc::oom-basics            # kernel OOM killer picks victim by oom_score; see perf::oom-killer for diagnosis
```

---

## systemd and System Services

```
topic::linux::systemd::concepts           # systemd: PID 1 init, unit-based, dependency-aware, parallel start, journal-integrated
topic::linux::systemd::unit-types         # .service, .socket, .timer, .target, .mount, .automount, .path, .device, .slice, .scope
topic::linux::systemd::unit-locations     # /lib/systemd/system (distro), /etc/systemd/system (admin override), /run/systemd/system (runtime)
topic::linux::systemd::unit-precedence    # /etc beats /run beats /lib — admin overrides win; systemd-delta shows overrides
topic::linux::systemd::enable-vs-start    # enable creates symlink in wants/requires/.target.wants (boot start); start runs now; --now does both
topic::linux::systemd::mask               # systemctl mask unit — symlink to /dev/null; prevents any activation, even by deps
topic::linux::systemd::service-file       # [Unit] Description, After=, Requires=; [Service] ExecStart, User, Restart=; [Install] WantedBy=
topic::linux::systemd::service-types      # Type=simple/forking/oneshot/notify/dbus/exec/idle — controls how systemd tracks main process
topic::linux::systemd::service-restart    # Restart=on-failure/always/no; RestartSec=5; StartLimitBurst, StartLimitIntervalSec
topic::linux::systemd::dependencies       # Requires (hard), Wants (soft), After (order), Before, Conflicts, BindsTo, PartOf
topic::linux::systemd::targets            # multi-user.target, graphical.target, rescue.target, emergency.target, default.target (symlink)
topic::linux::systemd::timer-units        # .timer file with OnCalendar=, OnBootSec=, OnUnitActiveSec= — replaces cron for systemd-managed jobs
topic::linux::systemd::socket-activation  # .socket unit defines ListenStream=; service started on first connection; allows lazy start
topic::linux::systemd::path-activation    # .path unit watches file/dir; PathExists=/ PathChanged= triggers associated service
topic::linux::systemd::drop-in            # systemctl edit unit — creates /etc/systemd/system/unit.d/override.conf — partial overrides
topic::linux::systemd::daemon-reload      # systemctl daemon-reload — required after editing unit files on disk
topic::linux::systemd::env-vars           # Environment="KEY=val" or EnvironmentFile=/etc/default/myapp — pass env to ExecStart
topic::linux::systemd::sandbox            # ProtectSystem=, ProtectHome=, PrivateTmp=, NoNewPrivileges=, CapabilityBoundingSet= — service hardening
topic::linux::systemd::slices             # .slice for resource control; system.slice (services), user.slice (sessions), machine.slice (containers)
topic::linux::systemd::resource-control   # CPUQuota=, MemoryMax=, IOWeight=, TasksMax= — cgroup-backed limits on services/slices
topic::linux::systemd::user-instance      # systemctl --user — per-user manager; ~/.config/systemd/user/; loginctl enable-linger
topic::linux::systemd::systemd-run        # systemd-run [--scope|--unit] cmd — run ad-hoc command as transient unit with resource limits
topic::linux::systemd::logind             # systemd-logind — session/seat management; loginctl list-sessions; HandlePowerKey
topic::linux::systemd::resolved           # systemd-resolved — DNS resolver stub on 127.0.0.53; /etc/resolv.conf is symlink
topic::linux::systemd::networkd           # systemd-networkd — declarative network config in /etc/systemd/network/*.network
topic::linux::systemd::tmpfiles           # systemd-tmpfiles — manages temp/runtime dirs; /etc/tmpfiles.d/*.conf; --create on boot
topic::linux::systemd::hostnamectl        # hostnamectl set-hostname — static/transient/pretty hostname via systemd
topic::linux::systemd::timedatectl        # timedatectl set-timezone / set-ntp — clock, timezone, NTP sync status
topic::linux::systemd::localectl          # localectl set-locale / set-keymap — system locale and console keymap
topic::linux::systemd::firstboot          # systemd-firstboot — set hostname, locale, root password at first boot (image provisioning)
```

---

## systemctl

The systemd manager CLI in full: unit model, lifecycle, enablement,
inspection, drop-in overrides, dependencies, targets, power, resource
control, user instances, timers, and failed-unit troubleshooting.

### Mental Model

```
topic::linux::systemctl::model::what      # systemctl: the primary CLI to control systemd, the PID 1 init and service manager
topic::linux::systemctl::model::unit      # unit: the object systemd manages; named like name.type (sshd.service, mnt.mount)
topic::linux::systemctl::model::unit-types # types: .service, .socket, .timer, .target, .mount, .automount, .path, .device, .slice, .scope
topic::linux::systemctl::model::default-service # if you omit the suffix, systemctl assumes .service: systemctl start nginx == nginx.service
topic::linux::systemctl::model::active-vs-enabled # active = running now; enabled = starts at boot — two independent states, often confused
topic::linux::systemctl::model::loaded-state # load state: loaded/not-found/masked/error — whether systemd could read the unit file
topic::linux::systemctl::model::active-states # active states: active, inactive, activating, deactivating, failed
topic::linux::systemctl::model::sub-states # sub-state: type-specific detail (running, exited, dead, listening, waiting, plugged)
topic::linux::systemctl::model::manager-state # systemctl controls the manager itself: daemon-reload, daemon-reexec, isolate, system power state
topic::linux::systemctl::model::needs-root # mutating actions (start/enable/edit) need root; queries (status/list-units) usually don't
```

---

### Basic Invocation

```
topic::linux::systemctl::invoke::bare     # systemctl (no args) == systemctl list-units — all loaded active units
topic::linux::systemctl::invoke::no-pager # systemctl --no-pager — write straight to stdout; essential in scripts and pipelines
topic::linux::systemctl::invoke::no-legend # systemctl --no-legend — drop the header/footer rows; cleaner machine parsing
topic::linux::systemctl::invoke::plain    # systemctl --plain — list output without tree indentation/markers
topic::linux::systemctl::invoke::output-json # systemctl list-units -o json / --output=json — structured output for tooling (newer systemd)
topic::linux::systemctl::invoke::quiet    # systemctl --quiet — suppress output; rely on exit code (is-active, is-enabled)
topic::linux::systemctl::invoke::version  # systemctl --version — systemd version and build features
topic::linux::systemctl::invoke::help     # systemctl --help; man systemctl; man systemd.unit / systemd.service for unit syntax
```

---

### Unit Lifecycle

```
topic::linux::systemctl::life::start      # systemctl start UNIT — activate a unit now; no effect on boot behavior
topic::linux::systemctl::life::stop       # systemctl stop UNIT — deactivate a unit now
topic::linux::systemctl::life::restart    # systemctl restart UNIT — stop then start; starts it even if it was stopped
topic::linux::systemctl::life::reload     # systemctl reload UNIT — reload config without restarting (only if ExecReload is defined)
topic::linux::systemctl::life::reload-or-restart # systemctl reload-or-restart UNIT — reload if supported, else restart; safe default in scripts
topic::linux::systemctl::life::try-restart # systemctl try-restart UNIT — restart ONLY if currently active; no-op if stopped
topic::linux::systemctl::life::try-reload-restart # systemctl try-reload-or-restart UNIT — conditional reload/restart only if active
topic::linux::systemctl::life::kill       # systemctl kill UNIT — send a signal to the unit's processes; --signal=SIGKILL, --kill-whom=main
topic::linux::systemctl::life::clean      # systemctl clean UNIT — remove runtime/state/cache/logs dirs of a stopped unit (RuntimeDirectory etc.)
topic::linux::systemctl::life::restart-vs-reload # reload preserves the process (re-read config); restart replaces it (drops connections, clears state)
```

---

### Enablement and Boot Behavior

```
topic::linux::systemctl::enable::enable   # systemctl enable UNIT — create WantedBy/RequiredBy symlinks so it starts at boot
topic::linux::systemctl::enable::disable  # systemctl disable UNIT — remove the boot symlinks; does not stop a running unit
topic::linux::systemctl::enable::enable-now # systemctl enable --now UNIT — enable AND start in one command; disable --now stops too
topic::linux::systemctl::enable::is-enabled # systemctl is-enabled UNIT — print enabled/disabled/static/masked/indirect; exit code reflects state
topic::linux::systemctl::enable::mask     # systemctl mask UNIT — symlink to /dev/null; makes it impossible to start, even as a dependency
topic::linux::systemctl::enable::unmask   # systemctl unmask UNIT — remove the mask symlink, restoring the ability to start it
topic::linux::systemctl::enable::static   # static: unit has no [Install] section — can't be enabled/disabled; pulled in only by dependency
topic::linux::systemctl::enable::indirect # indirect: enabled via an Alias or a unit that Also= pulls it in, not by a direct symlink
topic::linux::systemctl::enable::preset   # systemctl preset UNIT / preset-all — apply distro [Install] policy from /usr/lib/systemd/system-preset/
topic::linux::systemctl::enable::reenable # systemctl reenable UNIT — disable then enable; rebuild symlinks after [Install] section changes
topic::linux::systemctl::enable::enable-vs-start # enable ≠ start: enable only affects next boot; use --now or a separate start to act immediately
topic::linux::systemctl::enable::add-wants # systemctl add-wants TARGET UNIT — add a Wants dependency via symlink without editing files
```

---

### Status and Inspection

```
topic::linux::systemctl::status::status   # systemctl status UNIT — load/active state, main PID, cgroup tree, recent journal lines
topic::linux::systemctl::status::status-exit # status exit code: 0 active, 3 inactive/dead — scriptable but is-active is cleaner
topic::linux::systemctl::status::is-active # systemctl is-active UNIT — print active/inactive/failed; exit 0 only when active
topic::linux::systemctl::status::is-failed # systemctl is-failed UNIT — exit 0 if the unit is in the failed state
topic::linux::systemctl::status::cat      # systemctl cat UNIT — print the effective unit file(s) including drop-ins, with source paths
topic::linux::systemctl::status::show     # systemctl show UNIT — all properties as KEY=value; -p NAME to select one (e.g. -p ActiveState)
topic::linux::systemctl::status::show-manager # systemctl show (no unit) — manager-wide properties: Version, Architecture, NNames, default target
topic::linux::systemctl::status::list-dependencies # systemctl list-dependencies UNIT — recursive dependency tree; --reverse for what depends on it
topic::linux::systemctl::status::help-unit # systemctl help UNIT — open the unit's documentation (Documentation= man pages/URLs)
topic::linux::systemctl::status::lines    # systemctl status -n 50 / -l UNIT — control how many journal lines show; -l avoids truncation
```

---

### Listing and Filtering Units

```
topic::linux::systemctl::list::units      # systemctl list-units — loaded units (active by default); the default subcommand
topic::linux::systemctl::list::units-all  # systemctl list-units --all — include inactive/loaded-but-dead units in the listing
topic::linux::systemctl::list::type       # systemctl list-units --type=service / --type=timer — filter by unit type
topic::linux::systemctl::list::state      # systemctl list-units --state=failed / --state=running — filter by active/sub state
topic::linux::systemctl::list::unit-files # systemctl list-unit-files — installed unit files and their enable state (on disk, not loaded)
topic::linux::systemctl::list::failed     # systemctl --failed / list-units --state=failed — quick view of everything that failed
topic::linux::systemctl::list::sockets    # systemctl list-sockets — socket units with their listening address and activated service
topic::linux::systemctl::list::timers     # systemctl list-timers — timer units with next/last elapse times (see Timers section)
topic::linux::systemctl::list::pattern    # systemctl list-units 'ssh*' — glob-filter by unit name pattern
topic::linux::systemctl::list::is-system-running # systemctl is-system-running — overall manager state: running, degraded, starting, maintenance
```

---

### Unit File Editing and Overrides

```
topic::linux::systemctl::edit::edit       # systemctl edit UNIT — create a drop-in override.conf under /etc/systemd/system/UNIT.d/
topic::linux::systemctl::edit::full       # systemctl edit --full UNIT — edit a full copy of the unit in /etc/ (overrides the vendor file entirely)
topic::linux::systemctl::edit::drop-in-dir # drop-in: /etc/systemd/system/UNIT.d/*.conf — partial overrides merged over the vendor unit
topic::linux::systemctl::edit::drop-in-merge # merge rule: drop-ins add to or override individual directives; list directives reset with an empty value first
topic::linux::systemctl::edit::reset-list # reset a list directive (e.g. ExecStart=) in a drop-in by assigning it empty once, then the new value
topic::linux::systemctl::edit::revert     # systemctl revert UNIT — remove all drop-ins and full overrides, restoring the vendor unit
topic::linux::systemctl::edit::daemon-reload # systemctl daemon-reload — re-read unit files after editing; REQUIRED before changes take effect
topic::linux::systemctl::edit::daemon-reexec # systemctl daemon-reexec — re-execute the systemd manager itself (after upgrading systemd)
topic::linux::systemctl::edit::edit-no-reload # systemctl edit auto-runs daemon-reload; manual file edits do NOT — you must reload yourself
topic::linux::systemctl::edit::precedence # precedence: /etc/systemd/system beats /run beats /usr/lib; systemd-delta shows what overrides what
```

---

### Dependencies and Ordering

```
topic::linux::systemctl::deps::requires   # Requires= — hard dependency: if the required unit fails to start, this unit fails too
topic::linux::systemctl::deps::wants      # Wants= — soft dependency: pull in the wanted unit, but don't fail if it doesn't start
topic::linux::systemctl::deps::after-before # After=/Before= — ordering only (when), not requirement (whether); independent of Requires/Wants
topic::linux::systemctl::deps::requires-vs-after # Requires pulls a unit in; After orders it — you usually need BOTH for a real dependency
topic::linux::systemctl::deps::binds-to   # BindsTo= — like Requires but also stops this unit if the bound unit stops unexpectedly
topic::linux::systemctl::deps::part-of    # PartOf= — restart/stop propagates from the parent to this unit (but not start)
topic::linux::systemctl::deps::conflicts  # Conflicts= — starting one stops the other; mutual exclusion (e.g. two MTAs)
topic::linux::systemctl::deps::wanted-by  # WantedBy= in [Install] — which target pulls this unit in when enabled (usually multi-user.target)
topic::linux::systemctl::deps::list-deps  # systemctl list-dependencies UNIT — visualize the resolved dependency tree
topic::linux::systemctl::deps::list-deps-reverse # systemctl list-dependencies --reverse UNIT — what pulls THIS unit in
topic::linux::systemctl::deps::blame-ordering # systemd-analyze critical-chain UNIT — see the ordering chain that gated this unit's start
```

---

### Targets

```
topic::linux::systemctl::target::what     # target: a synchronization/grouping unit (.target) replacing SysV runlevels
topic::linux::systemctl::target::common   # common targets: multi-user.target (CLI), graphical.target (GUI), rescue.target, emergency.target
topic::linux::systemctl::target::get-default # systemctl get-default — show the boot target (default.target symlink)
topic::linux::systemctl::target::set-default # systemctl set-default multi-user.target — change the boot target (relinks default.target)
topic::linux::systemctl::target::isolate  # systemctl isolate rescue.target — switch to a target now, stopping units not in it
topic::linux::systemctl::target::runlevel-map # runlevel→target: 0 poweroff, 1 rescue, 3 multi-user, 5 graphical, 6 reboot
topic::linux::systemctl::target::rescue   # systemctl rescue — single-user maintenance mode (basic system + root shell)
topic::linux::systemctl::target::emergency # systemctl emergency — most minimal mode: root shell, almost nothing else started
topic::linux::systemctl::target::wants-dir # enabling a unit adds a symlink under <target>.wants/ — that's how targets pull units in
```

---

### System State and Power

```
topic::linux::systemctl::power::reboot    # systemctl reboot — restart the machine; --reboot-arg passes to the bootloader
topic::linux::systemctl::power::poweroff  # systemctl poweroff — halt and power down the machine
topic::linux::systemctl::power::halt      # systemctl halt — stop the CPU without powering off (rarely used vs poweroff)
topic::linux::systemctl::power::suspend   # systemctl suspend — suspend to RAM; hibernate (to disk); hybrid-sleep (both)
topic::linux::systemctl::power::soft-reboot # systemctl soft-reboot — restart userspace without the kernel/firmware reboot (fast; newer systemd)
topic::linux::systemctl::power::kexec     # systemctl kexec — reboot into a new kernel via kexec, skipping firmware/bootloader
topic::linux::systemctl::power::default   # systemctl default — return to the default target (e.g. exit rescue mode back to normal)
topic::linux::systemctl::power::reboot-vs-isolate # reboot/poweroff are real power actions; isolate only changes the active target within the running system
```

---

### Properties and Resource Control

```
topic::linux::systemctl::prop::show-property # systemctl show -p MainPID -p ActiveState UNIT — read specific runtime properties
topic::linux::systemctl::prop::set-property # systemctl set-property UNIT MemoryMax=500M — change a cgroup resource limit at runtime
topic::linux::systemctl::prop::set-property-runtime # systemctl set-property --runtime UNIT CPUQuota=20% — apply transiently (lost on reboot)
topic::linux::systemctl::prop::resource-directives # cgroup limits: MemoryMax, MemoryHigh, CPUQuota, CPUWeight, IOWeight, TasksMax
topic::linux::systemctl::prop::status-cgroup # systemctl status shows the unit's CGroup subtree — which processes belong to the unit
topic::linux::systemctl::prop::show-environment # systemctl show-environment — the manager's global environment block
topic::linux::systemctl::prop::set-environment # systemctl set-environment KEY=val / unset-environment KEY — manager-wide env for spawned units
topic::linux::systemctl::prop::freeze-thaw # systemctl freeze UNIT / thaw UNIT — suspend/resume all the unit's processes via cgroup freezer
```

---

### User and System Instances

```
topic::linux::systemctl::user::system-vs-user # system manager (PID 1, all users) vs per-user manager (one per logged-in user)
topic::linux::systemctl::user::user-flag  # systemctl --user start UNIT — operate on the calling user's own manager, no root needed
topic::linux::systemctl::user::user-unit-paths # user units: ~/.config/systemd/user/, /etc/systemd/user/, /usr/lib/systemd/user/
topic::linux::systemctl::user::lingering  # loginctl enable-linger USER — let a user's units run without an active login session
topic::linux::systemctl::user::user-daemon-reload # systemctl --user daemon-reload — reload the user manager after editing user units
topic::linux::systemctl::user::global     # systemctl --global enable UNIT — enable a user unit for ALL users by default
topic::linux::systemctl::user::run-user-dir # user manager runtime dir: $XDG_RUNTIME_DIR (/run/user/<uid>); DBus session must be reachable
```

---

### Timers

```
topic::linux::systemctl::timer::what      # .timer unit: time-based activation of a paired .service; the systemd replacement for cron
topic::linux::systemctl::timer::list-timers # systemctl list-timers --all — NEXT/LEFT, LAST/PASSED, UNIT, ACTIVATES columns for all timers
topic::linux::systemctl::timer::enable    # enable a timer (not the service): systemctl enable --now backup.timer — service runs on schedule
topic::linux::systemctl::timer::pairing   # foo.timer activates foo.service by default name match; Unit= overrides the target service name
topic::linux::systemctl::timer::oncalendar # OnCalendar= schedules wall-clock times; OnBootSec=/OnUnitActiveSec= schedule relative offsets
topic::linux::systemctl::timer::persistent # Persistent=true — run a missed timer at next boot (like anacron); state under /var/lib/systemd/timers
topic::linux::systemctl::timer::trigger-now # systemctl start foo.service — run the timer's job immediately, on demand, ignoring the schedule
topic::linux::systemctl::timer::vs-cron   # timers vs cron: structured journald logging, dependency-aware, randomized delays; cron is simpler/portable
```

---

### Remote and Container Managers

```
topic::linux::systemctl::remote::host     # systemctl -H user@host status UNIT — operate on a remote manager over SSH
topic::linux::systemctl::remote::machine  # systemctl -M container status UNIT — operate on a local container/VM manager via systemd-machined
topic::linux::systemctl::remote::root-context # combine -H/-M with sudo/privileges carefully; remote actions still require remote authorization
```

---

### Troubleshooting Failed Units

```
topic::linux::systemctl::trouble::status-first # start triage with systemctl status UNIT — shows Active=failed, exit code, and last journal lines
topic::linux::systemctl::trouble::reset-failed # systemctl reset-failed [UNIT] — clear the failed state and restart-rate-limit counters
topic::linux::systemctl::trouble::rate-limit # "start request repeated too quickly": StartLimitBurst hit — reset-failed, then fix the crash loop
topic::linux::systemctl::trouble::journal-unit # journalctl -u UNIT -b / -xe — read the unit's own logs; the real error is almost always here
topic::linux::systemctl::trouble::exit-code # status "status=N" maps to the program's exit code or a systemd exit code (e.g. 203/EXEC, 217/USER)
topic::linux::systemctl::trouble::not-found # "Unit not found": wrong name, missing daemon-reload after adding a file, or the unit is masked
topic::linux::systemctl::trouble::masked-confusion # a masked unit silently refuses to start; is-enabled/status reports "masked" — unmask to fix
topic::linux::systemctl::trouble::analyze-verify # systemd-analyze verify UNIT — lint a unit file for syntax/dependency errors before deploying
topic::linux::systemctl::trouble::analyze-blame # systemd-analyze blame / critical-chain — find which units slow boot when a target hangs
topic::linux::systemctl::trouble::needs-daemon-reload # status warns "changed on disk" → run daemon-reload; edits aren't live until then
```

---

### Practical Patterns

Real-world systemctl invocations worth encoding as cards. Each is a reusable
operational pattern, not just a flag reference.

```
topic::linux::systemctl::pattern::enable-now # systemctl enable --now app — install for boot AND start immediately in one step
topic::linux::systemctl::pattern::deploy-restart # systemctl daemon-reload && systemctl restart app — standard sequence after editing a unit file
topic::linux::systemctl::pattern::safe-config-push # systemctl reload-or-restart app — apply new config without dropping connections when possible
topic::linux::systemctl::pattern::check-active # systemctl is-active --quiet app && echo up — scriptable health check via exit code
topic::linux::systemctl::pattern::list-failed # systemctl --failed — first command after an incident to see what broke
topic::linux::systemctl::pattern::recover-failed # systemctl reset-failed app && systemctl start app — clear rate-limit, then start a crash-looped unit
topic::linux::systemctl::pattern::override-env # systemctl edit app → [Service] Environment="KEY=val" → daemon-reload → restart — inject config safely
topic::linux::systemctl::pattern::override-restart # systemctl edit app → Restart=on-failure / RestartSec=5 — add a restart policy via drop-in
topic::linux::systemctl::pattern::inspect-effective # systemctl cat app — see the merged vendor unit + drop-ins actually in effect
topic::linux::systemctl::pattern::find-boot-units # systemctl list-unit-files --state=enabled — audit what starts at boot
topic::linux::systemctl::pattern::stop-and-mask # systemctl disable --now app && systemctl mask app — fully retire a service so nothing can revive it
topic::linux::systemctl::pattern::switch-to-cli # systemctl set-default multi-user.target — boot to console instead of GUI on a server
topic::linux::systemctl::pattern::reload-everything # systemctl daemon-reload — after dropping a new unit file into /etc/systemd/system
topic::linux::systemctl::pattern::user-service # systemctl --user enable --now app && loginctl enable-linger $USER — user service that survives logout
topic::linux::systemctl::pattern::timer-on-demand # systemctl start backup.service — run a timer-scheduled job manually right now
```

---

## Logging

```
topic::linux::log::journald               # systemd-journald — binary structured log; persistent if /var/log/journal exists
topic::linux::log::journal-persistence    # mkdir -p /var/log/journal && systemctl restart systemd-journald — enable persistent journal
topic::linux::log::journal-config         # /etc/systemd/journald.conf — Storage=, SystemMaxUse=, MaxRetentionSec=, ForwardToSyslog=
topic::linux::log::syslog-facility        # facilities: kern, user, mail, daemon, auth, authpriv, cron, local0-7
topic::linux::log::syslog-severity        # 0 emerg, 1 alert, 2 crit, 3 err, 4 warning, 5 notice, 6 info, 7 debug
topic::linux::log::rsyslog                # /etc/rsyslog.conf, /etc/rsyslog.d/*.conf — rules: facility.severity → target
topic::linux::log::rsyslog-remote         # remote logging: *.* @host:514 (UDP) or @@host:514 (TCP) — central logging
topic::linux::log::logger                 # logger -t mytag -p user.info "msg" — write to syslog from scripts; tag and priority
topic::linux::log::logrotate              # /etc/logrotate.conf, /etc/logrotate.d/<service> — rotation, compression, retention, postrotate
topic::linux::log::logrotate-options      # daily/weekly/monthly, rotate N, compress, delaycompress, missingok, notifempty, sharedscripts
topic::linux::log::dmesg                  # dmesg / dmesg -T (timestamps) / dmesg -w (follow) — kernel ring buffer; also journalctl -k
topic::linux::log::wtmp-btmp              # /var/log/wtmp (logins, via last), /var/log/btmp (failed, via lastb), /var/run/utmp (current, via who/w)
topic::linux::log::auth-log               # /var/log/auth.log (Debian) / /var/log/secure (RH) — sudo, ssh, pam auth events
```

---

## journalctl

The journal query CLI in full: boot/time/unit/priority/field filtering,
output formats, storage and persistence, vacuuming, integrity, the field
reference, and operational patterns.

### Mental Model

```
topic::linux::journalctl::model::what     # journalctl: query/display tool for the systemd journal; reads journald's binary store
topic::linux::journalctl::model::journald # systemd-journald: daemon that collects logs (syslog, kernel, stdout/stderr of units) into a binary journal
topic::linux::journalctl::model::structured # journal entries are structured: each record is a set of key=value fields, not just a text line
topic::linux::journalctl::model::vs-syslog # vs syslog: journal is binary, indexed, structured, queryable by metadata; syslog is flat text files
topic::linux::journalctl::model::vs-tail-f # vs tail -f /var/log/*: journalctl knows units, boots, priorities — query by metadata, not just text grep
topic::linux::journalctl::model::sources  # sources: kernel ring buffer, syslog API, journal API, audit, and stdout/stderr of all systemd units
topic::linux::journalctl::model::default-output # default output: SYSLOG-like text, oldest first, piped through a pager (less); newest at bottom
topic::linux::journalctl::model::access-control # access: root/adm/systemd-journal group see all; normal users see only their own + public messages
topic::linux::journalctl::model::ordering # entries are time-ordered and de-duplicated across journal files; sorted by realtime/monotonic clock
```

---

### Basic Invocation

```
topic::linux::journalctl::invoke::all     # journalctl — show entire journal, oldest first, in the pager
topic::linux::journalctl::invoke::no-pager # journalctl --no-pager — write straight to stdout; essential in scripts and pipelines
topic::linux::journalctl::invoke::reverse # journalctl -r / --reverse — newest entries first
topic::linux::journalctl::invoke::tail-lines # journalctl -n [N] / --lines=N — show last N entries (default 10); like tail -n
topic::linux::journalctl::invoke::follow  # journalctl -f / --follow — live tail; show newest and append as they arrive (implies -n)
topic::linux::journalctl::invoke::follow-unit # journalctl -fu nginx — common combo: follow one unit's logs live
topic::linux::journalctl::invoke::pager-end # journalctl -e / --pager-end — jump straight to the end of the pager
topic::linux::journalctl::invoke::quiet   # journalctl -q / --quiet — suppress info/hint preamble (rotation notices, "-- No entries --")
topic::linux::journalctl::invoke::help    # journalctl --help; man journalctl; man systemd.journal-fields for field reference
```

---

### Boot Filtering

```
topic::linux::journalctl::boot::current   # journalctl -b / -b 0 — entries from the current boot only
topic::linux::journalctl::boot::previous  # journalctl -b -1 — previous boot; -b -2 two boots ago (negative = older)
topic::linux::journalctl::boot::by-id     # journalctl -b <boot-id> — entries from a specific boot by its 32-char hex ID
topic::linux::journalctl::boot::list      # journalctl --list-boots — table of recorded boots: index, boot ID, first/last timestamp
topic::linux::journalctl::boot::persistence-needed # -b -1 only works if the journal is persistent; volatile journals are lost on reboot
topic::linux::journalctl::boot::offset-positive # journalctl -b 1 — first recorded boot (positive offset counts from the oldest)
```

---

### Time Filtering

```
topic::linux::journalctl::time::since     # journalctl --since "2025-01-01 00:00:00" — entries at/after a timestamp
topic::linux::journalctl::time::until     # journalctl --until "2025-01-02 00:00:00" — entries up to a timestamp
topic::linux::journalctl::time::since-until # combine --since and --until to bound a window precisely
topic::linux::journalctl::time::relative  # journalctl --since "1 hour ago" / "10 min ago" / "yesterday" — human relative times
topic::linux::journalctl::time::keywords  # keywords: "today", "yesterday", "now", "tomorrow" accepted in --since/--until
topic::linux::journalctl::time::relative-signed # journalctl --since "-1h" / --until "+30min" — signed relative offsets from now
topic::linux::journalctl::time::date-only # --since "2025-01-01" — time defaults to 00:00:00 when omitted
topic::linux::journalctl::time::format    # accepted format: "YYYY-MM-DD HH:MM:SS"; timezone is local unless UTC requested
topic::linux::journalctl::time::utc       # journalctl --utc — display and interpret timestamps in UTC instead of local time
```

---

### Unit and Service Filtering

```
topic::linux::journalctl::unit-filter     # journalctl -u <unit> — filter the journal to one unit's logs; detail under journalctl::unit::*
topic::linux::journalctl::unit::system    # journalctl -u sshd / --unit=sshd.service — logs of a specific system unit
topic::linux::journalctl::unit::glob      # journalctl -u 'systemd-*' — glob-match unit names; quote to protect from the shell
topic::linux::journalctl::unit::multiple  # journalctl -u nginx -u php-fpm — multiple -u flags OR together (either unit)
topic::linux::journalctl::unit::user      # journalctl --user-unit=app.service — logs of a user (per-session) unit, not a system unit
topic::linux::journalctl::unit::user-journal # journalctl --user — the current user's own journal (combine with --user-unit)
topic::linux::journalctl::unit::vs-comm   # -u nginx matches the unit; _COMM=nginx matches the process name — subtly different scopes
topic::linux::journalctl::unit::slice     # journalctl _SYSTEMD_SLICE=user-1000.slice — all units within a slice (cgroup hierarchy)
```

---

### Priority and Severity Filtering

```
topic::linux::journalctl::priority::levels # syslog severities: 0 emerg, 1 alert, 2 crit, 3 err, 4 warning, 5 notice, 6 info, 7 debug
topic::linux::journalctl::priority::single # journalctl -p err — show entries at err AND more severe (lower number = higher severity)
topic::linux::journalctl::priority::names # -p accepts names or numbers: -p warning == -p 4; emerg/alert/crit/err/warning/notice/info/debug
topic::linux::journalctl::priority::range # journalctl -p warning..err — bounded severity range (4..3); both ends inclusive
topic::linux::journalctl::priority::cumulative # -p is cumulative toward more-severe: -p err includes err, crit, alert, emerg — not just err
topic::linux::journalctl::priority::field # equivalent field match: journalctl PRIORITY=3 — exact single severity, not cumulative
```

---

### Structured Field Matching

```
topic::linux::journalctl::match::syntax   # FIELD=value: journalctl _PID=1234 — match entries whose field equals value exactly
topic::linux::journalctl::match::and      # multiple different fields AND together: journalctl _SYSTEMD_UNIT=ssh.service _PID=999
topic::linux::journalctl::match::or-same-field # repeated same field ORs: journalctl _UID=0 _UID=1000 — entries from either UID
topic::linux::journalctl::match::plus-or  # + separator ORs whole match groups: journalctl _UID=0 + _PID=1 — (uid 0) OR (pid 1)
topic::linux::journalctl::match::comm     # journalctl _COMM=sshd — by executable/process name (truncated to 15 chars in _COMM)
topic::linux::journalctl::match::pid      # journalctl _PID=1234 — by process ID; combine with _BOOT_ID since PIDs are reused
topic::linux::journalctl::match::uid-gid  # journalctl _UID=1000 / _GID=1000 — by the user/group ID that generated the entry
topic::linux::journalctl::match::systemd-unit # journalctl _SYSTEMD_UNIT=cron.service — trusted unit attribution (set by journald, not the sender)
topic::linux::journalctl::match::exe      # journalctl _EXE=/usr/sbin/sshd — full path of the executable (not truncated, unlike _COMM)
topic::linux::journalctl::match::list-fields # journalctl -F _SYSTEMD_UNIT / --field=_COMM — list all distinct values a field has taken
topic::linux::journalctl::match::list-fields-all # journalctl -N / --fields — list all field names present in the journal
topic::linux::journalctl::match::reset    # within one command, matches accumulate; there is no in-command "reset" except the + OR separator
```

---

### Output Formats

```
topic::linux::journalctl::output::short   # -o short (default) — classic syslog line: timestamp host unit[pid]: message
topic::linux::journalctl::output::short-iso # -o short-iso — ISO 8601 timestamps; short-iso-precise adds microseconds
topic::linux::journalctl::output::short-precise # -o short-precise — wall-clock timestamps with microsecond precision
topic::linux::journalctl::output::short-monotonic # -o short-monotonic — seconds since boot instead of wall clock; good for boot timing
topic::linux::journalctl::output::short-full # -o short-full — full weekday/date/timezone timestamp; the format --since accepts
topic::linux::journalctl::output::verbose # -o verbose — every field of every entry, including hidden/underscore trusted fields
topic::linux::journalctl::output::json    # -o json — one JSON object per entry on one line; all fields preserved
topic::linux::journalctl::output::json-pretty # -o json-pretty — multi-line indented JSON; human-readable structured dump
topic::linux::journalctl::output::json-seq # -o json-seq — RFC 7464 sequence (RS-prefixed JSON); for streaming consumers
topic::linux::journalctl::output::cat     # -o cat — message text only, no timestamp/host/unit prefix; cleanest for piping
topic::linux::journalctl::output::export  # -o export — binary-safe serialized stream for transfer/backup (journal export format)
topic::linux::journalctl::output::with-unit # -o with-unit — like short but prefixes the systemd unit instead of the syslog tag
```

---

### Output Control

```
topic::linux::journalctl::control::output-fields # --output-fields=MESSAGE,_PID — restrict which fields appear (with verbose/json)
topic::linux::journalctl::control::all    # -a / --all — show all fields in full, including long/unprintable; don't ellipsize
topic::linux::journalctl::control::no-tail # -n all / --lines=all — with -f or -r, do not limit the number of lines
topic::linux::journalctl::control::no-hostname # --no-hostname — omit the hostname column from short output (cleaner local view)
topic::linux::journalctl::control::no-full # --no-full / --full — truncate fields to terminal width vs show them in full
topic::linux::journalctl::control::pager-disable # SYSTEMD_PAGER= / --no-pager — disable the pager; PAGER/SYSTEMD_PAGER env override the pager
topic::linux::journalctl::control::truncate-newlines # --truncate-newlines — keep only the first line of multi-line messages
topic::linux::journalctl::control::catalog # -x / --catalog — augment messages with explanatory help text from the message catalog
```

---

### Kernel and Dmesg

```
topic::linux::journalctl::kernel::dmesg   # journalctl -k / --dmesg — kernel messages only; the journald equivalent of dmesg
topic::linux::journalctl::kernel::boot    # journalctl -k -b -1 — kernel messages from the previous boot (dmesg can't do this)
topic::linux::journalctl::kernel::field   # equivalent match: journalctl _TRANSPORT=kernel — entries that came from the kernel ring buffer
topic::linux::journalctl::kernel::vs-dmesg # advantage over dmesg: persistent across reboots, timestamped in wall-clock, filterable by time
```

---

### Journal Storage and Persistence

```
topic::linux::journalctl::storage::volatile # default on many distros: journal in /run/log/journal — RAM-backed, lost on reboot
topic::linux::journalctl::storage::persistent # persistent journal in /var/log/journal — survives reboots; enables -b -1 history
topic::linux::journalctl::storage::enable-persistent # enable: mkdir -p /var/log/journal && systemctl restart systemd-journald (or Storage=persistent)
topic::linux::journalctl::storage::storage-modes # journald.conf Storage=: volatile | persistent | auto (persistent if /var/log/journal exists) | none
topic::linux::journalctl::storage::location # --directory=DIR / -D DIR — read journals from a specific directory (e.g. a mounted disk)
topic::linux::journalctl::storage::file   # --file=GLOB — read from specific journal file(s) instead of the system store
topic::linux::journalctl::storage::merge  # --merge / -m — merge entries from all available journals, including remote/other-host files
topic::linux::journalctl::storage::root   # --root=DIR — operate on a journal under an alternate root (e.g. a mounted broken system)
topic::linux::journalctl::storage::file-naming # files: system.journal (current), system@<seq>.journal (rotated), user-<uid>.journal
topic::linux::journalctl::storage::rotation # journalctl --rotate — force journald to rotate (close current, start new file) immediately
```

---

### Disk Usage and Maintenance

```
topic::linux::journalctl::maint::disk-usage # journalctl --disk-usage — total size the journal currently occupies on disk
topic::linux::journalctl::maint::vacuum-size # journalctl --vacuum-size=500M — delete oldest archived files until under the size limit
topic::linux::journalctl::maint::vacuum-time # journalctl --vacuum-time=2weeks — delete archived files older than the given age
topic::linux::journalctl::maint::vacuum-files # journalctl --vacuum-files=10 — keep at most N journal files, delete oldest beyond that
topic::linux::journalctl::maint::vacuum-active # vacuuming only removes ARCHIVED files; the active file is untouched — rotate first to reclaim it
topic::linux::journalctl::maint::config-limits # journald.conf: SystemMaxUse=, SystemKeepFree=, SystemMaxFileSize=, MaxRetentionSec= cap growth
topic::linux::journalctl::maint::rotate-then-vacuum # journalctl --rotate --vacuum-time=1s — common combo to aggressively free space now
```

---

### Integrity and Verification

```
topic::linux::journalctl::verify::verify  # journalctl --verify — check internal consistency of journal files; reports corruption
topic::linux::journalctl::verify::fss-setup # journalctl --setup-keys — Forward Secure Sealing: generate sealing key to detect tampering
topic::linux::journalctl::verify::fss-verify # journalctl --verify with FSS verification key proves logs were not altered after sealing
topic::linux::journalctl::verify::seal-interval # --interval= with --setup-keys sets how often the journal is sealed (tradeoff: detail vs overhead)
```

---

### Journal Field Reference

The journal stores many fields per entry. Trusted fields (set by journald, not
the sender) are prefixed with an underscore. `man systemd.journal-fields` is the
authoritative list.

```
topic::linux::journalctl::field::message  # MESSAGE — the human-readable log text itself
topic::linux::journalctl::field::priority # PRIORITY — syslog severity 0–7 (set by sender; trust with care)
topic::linux::journalctl::field::syslog-facility # SYSLOG_FACILITY / SYSLOG_IDENTIFIER — facility code and program tag for syslog-origin entries
topic::linux::journalctl::field::pid      # _PID — process ID of the sender (trusted; journald-attributed)
topic::linux::journalctl::field::uid-gid  # _UID / _GID — user and group ID of the sending process (trusted)
topic::linux::journalctl::field::comm     # _COMM — process name, truncated to 15 chars; _EXE is the full executable path
topic::linux::journalctl::field::cmdline  # _CMDLINE — full command line of the sending process
topic::linux::journalctl::field::systemd-unit # _SYSTEMD_UNIT / _SYSTEMD_USER_UNIT — unit the process belongs to (trusted attribution)
topic::linux::journalctl::field::systemd-cgroup # _SYSTEMD_CGROUP / _SYSTEMD_SLICE — cgroup path and slice of the sender
topic::linux::journalctl::field::boot-id  # _BOOT_ID — kernel boot ID; disambiguates reused PIDs across reboots
topic::linux::journalctl::field::machine-id # _MACHINE_ID / _HOSTNAME — host identity fields; key for merged multi-host journals
topic::linux::journalctl::field::transport # _TRANSPORT — how the entry arrived: kernel, syslog, journal, stdout, audit, driver
topic::linux::journalctl::field::source-realtime # _SOURCE_REALTIME_TIMESTAMP — sender's own timestamp vs journald receive time
topic::linux::journalctl::field::trusted-vs-user # underscore-prefixed = trusted (journald-set); plain = user fields (sender-supplied, spoofable)
topic::linux::journalctl::field::message-id # MESSAGE_ID — 128-bit catalog ID linking a message type to catalog help text (-x)
topic::linux::journalctl::field::code-fields # CODE_FILE / CODE_LINE / CODE_FUNC — source location for entries logged via the journal API
```

---

### Advanced Filtering and Composition

```
topic::linux::journalctl::filter::grep    # journalctl -g 'pattern' / --grep= — filter MESSAGE by regex inside journalctl (PCRE)
topic::linux::journalctl::filter::grep-case # --case-sensitive=yes/no — control -g case sensitivity; default is smart-case
topic::linux::journalctl::filter::combine-time-unit # journalctl -u nginx --since today -p err — stack unit + time + priority filters
topic::linux::journalctl::filter::field-plus-grep # journalctl _SYSTEMD_UNIT=app.service -g 'timeout' — narrow by metadata, then regex the text
topic::linux::journalctl::filter::pipe-grep # journalctl --no-pager | grep — fall back to text grep when -g is unavailable (older versions)
topic::linux::journalctl::filter::json-jq # journalctl -o json --no-pager | jq 'select(.PRIORITY=="3")' — structured post-processing
topic::linux::journalctl::filter::output-fields-csv # journalctl -o json | jq -r '[._PID,.MESSAGE]|@csv' — build CSV from structured fields
topic::linux::journalctl::filter::count   # journalctl -u sshd --since today | wc -l — count matching lines (with --no-pager)
```

---

### Remote and Export

```
topic::linux::journalctl::remote::export-format # journalctl -o export > dump — serialize journal to the binary-safe export format for transfer
topic::linux::journalctl::remote::gatewayd # systemd-journal-gatewayd — HTTP(S) endpoint serving the journal; query remotely over the network
topic::linux::journalctl::remote::remote-upload # systemd-journal-upload — push local journal to a remote collector (systemd-journal-remote)
topic::linux::journalctl::remote::remote-collect # systemd-journal-remote — receive journals from other hosts; store under /var/log/journal/remote
topic::linux::journalctl::remote::read-remote # journalctl --file=/var/log/journal/remote/*.journal — read collected remote journals locally
topic::linux::journalctl::remote::merge-hosts # journalctl -m / --merge across collected host journals; filter by _HOSTNAME / _MACHINE_ID
```

---

### Practical Patterns

Real-world journalctl invocations worth encoding as cards. Each is a reusable
operational pattern, not just a flag reference.

```
topic::linux::journalctl::pattern::live-service # journalctl -fu nginx — live-tail one service while reproducing an issue
topic::linux::journalctl::pattern::last-boot-errors # journalctl -b -p err — all errors-and-worse from the current boot, fastest triage view
topic::linux::journalctl::pattern::prev-boot-crash # journalctl -b -1 -p err -e — jump to the end of the previous boot's errors after a crash/reboot
topic::linux::journalctl::pattern::service-since # journalctl -u app --since "10 min ago" — recent logs for one unit during an incident window
topic::linux::journalctl::pattern::kernel-oops # journalctl -k -b -p warning — kernel warnings/errors this boot (OOM, hardware, driver issues)
topic::linux::journalctl::pattern::oom-kill # journalctl -k -g 'Out of memory|oom-kill' — find the OOM killer's victims after a memory event
topic::linux::journalctl::pattern::ssh-auth # journalctl -u ssh -g 'Failed password' --since today — failed SSH logins for the day
topic::linux::journalctl::pattern::boot-timing # journalctl -b -o short-monotonic — wall-clock-free boot timeline; pair with systemd-analyze
topic::linux::journalctl::pattern::follow-multi # journalctl -f -u nginx -u php-fpm — follow several related services in one stream
topic::linux::journalctl::pattern::disk-pressure # journalctl --disk-usage then --vacuum-size=200M — reclaim space when /var/log fills up
topic::linux::journalctl::pattern::json-pipeline # journalctl -o json --no-pager -u app | jq -r .MESSAGE — extract clean message text via jq
topic::linux::journalctl::pattern::audit-user # journalctl _UID=1000 --since today — everything one user's processes logged today
topic::linux::journalctl::pattern::what-unit-logged # journalctl -F _SYSTEMD_UNIT — discover which units exist in the journal before drilling in
topic::linux::journalctl::pattern::since-last-look # journalctl --since "$(uptime -s)" -p err — errors since the system last booted, by uptime time
topic::linux::journalctl::pattern::cron-debug # journalctl -u 'cron*' -t CRON --since today — debug a missed cron job by unit + syslog tag
```

---

## Task Scheduling — cron, crontab, at, systemd timers

```
topic::linux::cron::system-tabs           # /etc/crontab — system-wide; has extra USER field: minute hour dom mon dow USER command
topic::linux::cron::syntax                # m h dom mon dow cmd; * (any), */N (step), 1-5 (range), 1,3,5 (list); 0–59 0–23 1–31 1–12 0–7
topic::linux::cron::special-strings       # @reboot, @yearly/@annually, @monthly, @weekly, @daily/@midnight, @hourly — friendly shortcuts
topic::linux::cron::dirs                  # /etc/cron.d/ (drop-in tabs), /etc/cron.{hourly,daily,weekly,monthly}/ (script dirs, run-parts)
topic::linux::cron::env                   # cron has minimal env: PATH=/usr/bin:/bin; set PATH and other vars at top of crontab
topic::linux::cron::output                # by default cron emails stdout/stderr to user; redirect to log/null: cmd >>log 2>&1
topic::linux::cron::allow-deny            # /etc/cron.allow (whitelist) and /etc/cron.deny (blacklist) — control who can use crontab
topic::linux::crontab::edit               # crontab -e — edit your user crontab via $EDITOR; stored in /var/spool/cron/crontabs/
topic::linux::crontab::list-remove        # crontab -l (list), crontab -r (REMOVE ALL — no confirmation!); prefer -e over -r
topic::linux::crontab::other-user         # crontab -u user -e/-l — manage another user's crontab (root only)
topic::linux::anacron::concepts           # anacron — for systems not running 24/7; runs daily/weekly/monthly if last run was too long ago
topic::linux::anacron::config             # /etc/anacrontab: period delay job-id command; tracks last run in /var/spool/anacron/
topic::linux::at::concepts                # at — schedule one-off jobs; at 10am tomorrow / at now + 5 minutes; atq, atrm; atd daemon
topic::linux::at::allow-deny              # /etc/at.allow / /etc/at.deny — control who can submit at jobs
topic::linux::at::batch                   # batch — like at but runs when load average drops below threshold
topic::linux::systemd-timer::onCalendar   # OnCalendar=*-*-* 02:00:00 — like cron; OnBootSec=, OnUnitActiveSec= — relative timing
topic::linux::systemd-timer::persistent   # Persistent=true — catch up missed runs if system was off (analogous to anacron)
topic::linux::systemd-timer::vs-cron      # systemd timers: structured logs, dependency-aware, no PATH surprises; cron: portable, simpler
topic::linux::systemd-timer::list-debug   # systemctl list-timers --all; systemd-analyze calendar "expr" — verify OnCalendar expressions
```

---

## Cron Expressions — Model and Fields

Cron expression syntax across schedulers lives under `linux::cron::*`: the match-pattern mental model, the field
layout, and field values. The one-line overview card stays `cron::syntax` above.

The mental model: most broken cron jobs come from the day-of-week OR surprise or the minimal-environment surprise.

```
topic::linux::cron::model::what-it-is         # cron: a time-based job scheduler; a cron expression describes WHEN, a crontab line pairs it with a command
topic::linux::cron::model::daemon             # a long-running daemon (crond) wakes every minute, matches each entry against the current time, and runs matches
topic::linux::cron::model::minute-resolution  # standard cron's finest granularity is one minute — there is no sub-minute scheduling in five-field cron
topic::linux::cron::model::match-not-interval # an expression is a MATCH pattern on wall-clock fields, not an interval timer — `*/20` means "minutes divisible by 20", not "20 min after last run"
topic::linux::cron::model::all-fields-and     # a time fires only if EVERY field matches the current time — fields are ANDed together (the DoM/DoW pair is the one exception)
topic::linux::cron::model::stateless          # cron keeps no memory of the last run; if the daemon is down at the matching minute, the run is simply missed (see anacron)
topic::linux::cron::model::local-time         # matching uses the system's local time by default — the single biggest source of "it ran at the wrong time" confusion
topic::linux::cron::model::read-before-write  # read an existing expression field-by-field before editing; verify with a tool rather than trusting intuition
```

```
topic::linux::cron::field::order                # order left to right: minute, hour, DoM, month, DoW; a classic mnemonic is "M H DoM Mon DoW"
topic::linux::cron::field::minute               # field 1 — minute: 0–59
topic::linux::cron::field::hour                 # field 2 — hour: 0–23 (24-hour clock; there is no 24)
topic::linux::cron::field::day-of-month         # field 3 — day of month: 1–31
topic::linux::cron::field::month                # field 4 — month: 1–12 (or JAN–DEC names)
topic::linux::cron::field::day-of-week          # field 5 — day of week: 0–7 (or SUN–SAT names); 0 and 7 both mean Sunday
topic::linux::cron::field::whitespace-separated # fields are separated by one or more spaces/tabs; the command is everything after the fifth field
topic::linux::cron::field::command-is-rest      # the command runs under /bin/sh; it can contain spaces — cron does not split it beyond the fifth field
topic::linux::cron::field::sixth-is-command     # in a USER crontab the sixth token onward is the command; in a SYSTEM crontab the sixth token is a username (see file format)
```

```
topic::linux::cron::value::single          # a single number matches exactly that value: `0` in the minute field means minute zero
topic::linux::cron::value::dow-zero-seven  # DoW 0 = Sunday and 7 = Sunday (both valid); 1 = Monday ... 6 = Saturday
topic::linux::cron::value::hour-zero-based # hour 0 is midnight, 23 is 11pm; there is no hour 24 — `0` is the top of the day
topic::linux::cron::value::dom-1-based     # DoM is 1-based (1–31); there is no day 0 — contrast the 0-based minute/hour fields
topic::linux::cron::value::out-of-range    # values outside a field's range are rejected by most parsers; some silently clamp — never rely on clamping
topic::linux::cron::value::invalid-dom     # DoM 30 in February never fires; DoM 31 skips short months — the entry is valid but simply never matches those months
```

Seconds and extended fields: five-field cron vs six-field (Quartz, Spring) and seven-field (Quartz year) dialects.

```
topic::linux::cron::sec::standard-has-none      # standard five-field cron has NO seconds field — the finest resolution is one minute
topic::linux::cron::sec::six-field-seconds      # six-field dialects PREPEND a seconds field: `sec min hour DoM month DoW` (Quartz, Spring, many libraries)
topic::linux::cron::sec::off-by-one-field       # pasting a six-field expression into a five-field parser (or vice-versa) shifts every field — a very common breakage
topic::linux::cron::sec::quartz-seven           # Quartz allows an optional SEVENTH field for year (1970–2099): `sec min hour DoM month DoW year`
topic::linux::cron::sec::quartz-required-fields # Quartz needs at least 6 fields (year optional) and requires `?` in one of DoM/DoW
topic::linux::cron::sec::spring-six             # Spring `@Scheduled(cron=...)` uses exactly six fields (seconds first) and supports macros + `L W #` since 5.3
topic::linux::cron::sec::identify-by-count      # count the fields FIRST: 5 = classic, 6 = seconds-prefixed (or system-crontab user field — context decides), 7 = Quartz with year
```

---

## Cron Expressions — Operators, DoM/DoW, Names, Macros

The four operators of standard five-field cron.

```
topic::linux::cron::char::asterisk               # `*` — every value in the field ("all"): `*` in the hour field means every hour
topic::linux::cron::char::comma                  # `,` — a list of discrete values: `0,15,30,45` in minutes fires four times an hour
topic::linux::cron::char::hyphen                 # `-` — an inclusive range: `1-5` in DoW is Monday through Friday
topic::linux::cron::char::slash-step             # `/` — a step: `*/15` fires every 15th value (0,15,30,45); step means "skip by N"
topic::linux::cron::char::step-on-range          # step on a range: `0-30/10` fires at 0,10,20,30 — the step counts within the range only
topic::linux::cron::char::step-from-value        # `N/step` (e.g. `5/10`) is read as `N-max/step` in Vixie/cronie: start at N, step to the field max — but this is implementation-dependent
topic::linux::cron::char::step-alignment         # steps align to the field's start, not to any calendar boundary: `*/7` on DoM fires 1,8,15,22,29 then restarts at 1 — NOT every 7 days
topic::linux::cron::char::combine                # combine freely: `0,30 9-17 * * 1-5` = on the hour and half-hour, 9am–5pm, Mon–Fri
topic::linux::cron::char::list-of-ranges         # lists can contain ranges and steps: `0-9,30-39` or `1-5,15-19`
topic::linux::cron::char::asterisk-vs-full-range # `*` and `0-59` match the same set, but `*/5` and `0-59/5` also match — `*` is the idiomatic "every"
```

Extended operators — not standard cron: they come from Quartz and Spring's `@Scheduled` dialect; a plain crontab rejects them.

```
topic::linux::cron::ext::question          # `?` — "no specific value"; used in DoM or DoW to say "don't care" (Quartz requires it in exactly one of the two; in Spring it is an optional alternative to `*`)
topic::linux::cron::ext::question-why      # `?` exists because Quartz forbids specifying BOTH DoM and DoW — one must be `?` to disambiguate intent
topic::linux::cron::ext::last-l            # `L` — "last": in DoM, `L` = last day of the month; in DoW, `L` = Saturday (the last day)
topic::linux::cron::ext::last-weekday-dow  # `6L` in DoW = the last Friday of the month (day-number + `L`)
topic::linux::cron::ext::last-offset       # `L-3` in DoM = the third-from-last day of the month (Quartz)
topic::linux::cron::ext::last-weekday-lw   # `LW` in DoM = the last WEEKDAY (Mon–Fri) of the month
topic::linux::cron::ext::weekday-w         # `W` — nearest weekday: `15W` = the weekday nearest the 15th (won't cross into another month)
topic::linux::cron::ext::nth-hash          # `#` — nth weekday: `6#3` in DoW = the third Friday of the month
topic::linux::cron::ext::jenkins-hash      # `H` — Jenkins-only: a hash that deterministically spreads load; `H H * * *` picks a fixed random minute/hour per job to avoid thundering herds
topic::linux::cron::ext::flavour-gate      # `? L W #` are Quartz/Spring extensions; a plain Vixie crontab rejects them — check the target scheduler before using
```

Day-of-month vs day-of-week: the single most surprising rule in cron.

```
topic::linux::cron::domdow::or-semantics     # when BOTH DoM and DoW are restricted (neither is `*`), cron fires when EITHER matches — it is a UNION (OR), not an intersection (AND)
topic::linux::cron::domdow::classic-trap     # `0 0 13 * 5` does NOT mean "Friday the 13th" — it means "the 13th OR any Friday"; both fire independently
topic::linux::cron::domdow::one-wildcard     # if EITHER field is `*`, the OR quirk disappears — only the restricted field constrains the schedule (the common, intuitive case)
topic::linux::cron::domdow::intersection-fix # to require "the 13th AND a Friday", cron cannot do it directly — gate inside the command: `[ "$(date +\%u)" = 5 ] && job`
topic::linux::cron::domdow::posix-mandated   # this OR behavior is specified by POSIX — it is a feature, not a bug, and is consistent across Vixie/cronie
topic::linux::cron::domdow::quartz-differs   # Quartz sidesteps the quirk by requiring `?` in one of the two fields — you never restrict both; Spring accepts `?` but does not require it
topic::linux::cron::domdow::mental-check     # rule of thumb: if you've restricted both DoM and DoW, stop and ask whether you meant OR — you almost certainly meant AND
```

```
topic::linux::cron::names::months             # months accept three-letter names: JAN FEB MAR ... DEC (case-insensitive)
topic::linux::cron::names::weekdays           # weekdays accept three-letter names: SUN MON TUE WED THU FRI SAT (case-insensitive)
topic::linux::cron::names::readability        # `0 0 * * MON` is clearer than `0 0 * * 1` — names reduce off-by-one and 0-vs-7 mistakes
topic::linux::cron::names::no-ranges-portable # named ranges like `MON-FRI` work in Vixie/cronie and Quartz, but portability varies — numeric ranges are the safest
topic::linux::cron::names::no-step-on-names   # steps generally don't combine with names (`JAN/2` is unreliable) — use numbers when stepping
topic::linux::cron::names::sun-ambiguity      # `SUN` maps to 0; combined with the 0/7 duality it's the field most prone to off-by-one — double-check Sunday jobs
```

Nickname macros and their five-field expansions; `special-strings` above is the overview card.

```
topic::linux::cron::macro::yearly               # `@yearly` (alias `@annually`) = `0 0 1 1 *` — once a year at midnight, Jan 1
topic::linux::cron::macro::monthly              # `@monthly` = `0 0 1 * *` — midnight on the first of every month
topic::linux::cron::macro::weekly               # `@weekly` = `0 0 * * 0` — midnight every Sunday
topic::linux::cron::macro::daily                # `@daily` (alias `@midnight`) = `0 0 * * *` — every day at midnight
topic::linux::cron::macro::hourly               # `@hourly` = `0 * * * *` — the top of every hour
topic::linux::cron::macro::reboot               # `@reboot` — run once when the cron daemon starts (typically at boot); NOT time-based; unsupported in some cron flavors
topic::linux::cron::macro::reboot-caveats       # `@reboot` timing depends on when crond starts in the boot sequence; not guaranteed early, not re-run on daemon reload
topic::linux::cron::macro::readability-tradeoff # macros are self-documenting but hide the exact time; use them for the common cases, explicit fields when the minute matters
topic::linux::cron::macro::flavour-support      # macros are a Vixie/cronie extension; Quartz doesn't support them, Spring added `@yearly`/`@daily` etc. in 5.3
```

---

## Cron — Crontab Files, Environment, Timezones

Crontab file format beyond `cron::system-tabs` and `cron::dirs`.

```
topic::linux::cron::file::user-crontab       # a user crontab: five time fields + command; no username field; runs as the crontab's owner
topic::linux::cron::file::run-parts          # `run-parts` executes every valid script in a directory; filenames must match a strict charset (no dots) or they're skipped silently
topic::linux::cron::file::comments           # lines starting with `#` are comments; inline comments after the command are NOT supported and become part of the command
topic::linux::cron::file::blank-lines        # blank lines are ignored; env-var assignments and entries can be interleaved
topic::linux::cron::file::trailing-newline   # older cron requires a trailing newline — the last line without one may be silently ignored; always end the file with a newline
topic::linux::cron::file::one-entry-per-line # each job is a single line; a command spanning lines must use `\` continuation, which is rarely worth it — call a script instead
topic::linux::cron::file::percent-newline    # a literal `%` in the command means "newline / start of stdin"; escape it as `\%` (a frequent `date +%Y` breakage)
```

The `crontab` command beyond `crontab::edit`, `crontab::list-remove`, and `crontab::other-user`.

```
topic::linux::crontab::r-vs-e-danger       # `-r` sits next to `-e` on the keyboard and removes without asking — a notorious way to wipe a crontab by fat-finger
topic::linux::crontab::install-file        # `crontab <file>` — replace the crontab wholesale from a file; the basis of version-controlled crontabs
topic::linux::crontab::backup-first        # safe edit habit: `crontab -l > backup.txt` before `-e` or `-r`, so a mistake is one command to undo
topic::linux::crontab::spool-location      # installed crontabs live in a spool dir (e.g. `/var/spool/cron/crontabs/`), not edited directly — always go through `crontab`
topic::linux::crontab::reload              # the daemon detects crontab changes automatically after `crontab -e`; no explicit reload needed for user crontabs
```

Execution environment details under `cron::env` — the "works in my shell, fails in cron" bugs.

```
topic::linux::cron::env::absolute-paths    # safest habit: use absolute paths for every binary and file in a cron command; don't rely on inherited PATH
topic::linux::cron::env::shell             # SHELL defaults to `/bin/sh` (often dash, not bash); bashisms fail — set `SHELL=/bin/bash` or write POSIX sh
topic::linux::cron::env::home              # HOME is set from the user's passwd entry; other vars you rely on interactively (from .bashrc) are absent — .bashrc is NOT sourced
topic::linux::cron::env::no-tty            # jobs run with no controlling terminal; anything expecting a TTY (prompts, `less`, colors) misbehaves
topic::linux::cron::env::mailto            # `MAILTO=you@example.com` — where stdout/stderr of jobs is emailed; unset defaults to the crontab owner
topic::linux::cron::env::mailto-empty      # `MAILTO=""` — disable all job email; use when jobs are noisy and you rely on logs instead
topic::linux::cron::env::silent-failure    # if no mail is configured and output is redirected to /dev/null, a failing job is invisible — log or alert explicitly
topic::linux::cron::env::debug-env         # to reproduce cron's env: `env -i /bin/sh -c 'your command'` — strips your shell's variables like cron does
```

Timezones and DST.

```
topic::linux::cron::tz::system-local       # by default cron matches against the SYSTEM local timezone; change the box's TZ and every job shifts
topic::linux::cron::tz::cron-tz-var        # `CRON_TZ=UTC` (Vixie/cronie) at the top of a crontab sets the timezone for entries BELOW it — per-crontab tz control
topic::linux::cron::tz::prefer-utc         # scheduling in UTC avoids DST ambiguity entirely; a strong default for servers and anything cross-region
topic::linux::cron::tz::dst-spring-forward # spring-forward skips an hour (e.g. 2:00→3:00): a job at 2:30 may NOT run that day because the wall-clock time never occurs
topic::linux::cron::tz::dst-fall-back      # fall-back repeats an hour: a job in the repeated hour may run TWICE; cronie has special handling but behavior varies
topic::linux::cron::tz::avoid-dst-window   # practical rule: don't schedule critical jobs between ~01:00 and 03:00 local time to sidestep DST edge cases
topic::linux::cron::tz::cloud-utc-only     # many managed schedulers (GitHub Actions, some AWS) run in UTC only — you convert to local yourself
topic::linux::cron::tz::daemon-restart     # changing the system timezone may require restarting crond for the change to take effect on schedule matching
```

---

## Cron — Dialects and Implementations

The same-looking expression means different things across schedulers: Vixie/cronie, POSIX, anacron, Quartz, Spring,
Kubernetes `CronJob`, AWS EventBridge, GitHub Actions, node-cron, and systemd timers.

```
topic::linux::cron::impl::vixie-cronie     # Vixie cron / cronie: the Linux reference; five-field, `@` macros, `CRON_TZ`, `/etc/cron.d`, `@reboot` — the baseline everything else is compared to
topic::linux::cron::impl::posix            # POSIX cron: the portable subset — five numeric fields, `*`, lists `,`, ranges `-`, DoW 0–6 (0 = Sunday); no `/` steps, no names, no 7 for Sunday, no macros, no `?`/`L`/`W`/`#`, no `CRON_TZ`
topic::linux::cron::impl::anacron-vs-cron  # cron assumes an always-on machine and skips missed runs; anacron is for intermittently-on machines and never skips daily/weekly/monthly work
topic::linux::cron::impl::quartz           # Quartz (Java): six/seven fields with seconds and optional year; `? L W #`; no `@` macros; the canonical "extended cron"
topic::linux::cron::impl::spring           # Spring `@Scheduled(cron=...)`: six fields (seconds first); own parser; supports macros and `L W #`; `"-"` disables the trigger
topic::linux::cron::impl::k8s-cronjob      # Kubernetes `CronJob.spec.schedule`: standard five-field cron (UTC unless `spec.timeZone` set); pair with `concurrencyPolicy` and `startingDeadlineSeconds`
topic::linux::cron::impl::aws-eventbridge  # AWS EventBridge `cron(...)`: SIX fields `min hour DoM month DoW year`, UTC only, uses `?`, and `*` may not appear in both DoM and DoW
topic::linux::cron::impl::aws-rate         # AWS also offers `rate(5 minutes)` interval expressions as a simpler alternative to cron for fixed intervals
topic::linux::cron::impl::github-actions   # GitHub Actions `on.schedule.cron`: standard five-field POSIX, UTC only, 5-minute minimum granularity, and runs may be delayed under load
topic::linux::cron::impl::node-cron        # node-cron and similar JS libraries: optional six-field with seconds; in-process (die with the process) — not a system daemon
topic::linux::cron::impl::choose           # picking: cron for simple always-on Linux jobs; anacron for laptops; systemd timers for logging/catch-up; Quartz/Spring in the JVM; managed cron in cloud/CI
```

---

## Cron — Recipes, Pitfalls, Debugging

Expressions you actually reach for; standard five-field unless noted.

```
topic::linux::cron::recipe::every-minute       # `* * * * *` — every minute (rarely what you want; usually a mistake or a load test)
topic::linux::cron::recipe::every-n-minutes    # `*/5 * * * *` — every five minutes; change the step for other intervals that divide 60
topic::linux::cron::recipe::every-hour         # `0 * * * *` — top of every hour (equivalent to `@hourly`)
topic::linux::cron::recipe::daily-time         # `30 2 * * *` — every day at 02:30 local time
topic::linux::cron::recipe::twice-daily        # `0 0,12 * * *` — midnight and noon, using a list in the hour field
topic::linux::cron::recipe::weekdays-morning   # `0 9 * * 1-5` — 9am every weekday (Mon–Fri)
topic::linux::cron::recipe::business-hours     # `*/15 9-17 * * 1-5` — every 15 min, 9am–5pm, weekdays — the classic "office hours" job
topic::linux::cron::recipe::weekly             # `0 3 * * 0` — 3am every Sunday (equivalent to `@weekly`)
topic::linux::cron::recipe::monthly-first      # `0 0 1 * *` — midnight on the first of the month (equivalent to `@monthly`)
topic::linux::cron::recipe::last-day-hack      # standard cron can't do "last day of month"; run daily and gate: `[ "$(date -d tomorrow +\%d)" = 01 ] && job` (Quartz/Spring: use `L`)
topic::linux::cron::recipe::nth-weekday-quartz # "third Friday at 9am" in six-field dialects: Quartz `0 0 9 ? * 6#3` (1 = Sunday, so Friday is 6), Spring `0 0 9 ? * 5#3` (0 or 7 = Sunday, so Friday is 5) — `#` does what standard cron cannot
topic::linux::cron::recipe::quarterly          # `0 0 1 1,4,7,10 *` — first of each quarter, using a month list
topic::linux::cron::recipe::overlap-guard      # wrap long jobs with `flock`: `* * * * * flock -n /tmp/job.lock /path/job.sh` prevents overlapping runs when a run exceeds the interval
```

```
topic::linux::cron::pitfall::dom-dow-or           # restricting both DoM and DoW gives an OR (union), not the AND you probably meant — the #1 cron bug
topic::linux::cron::pitfall::step-not-interval    # `*/7` on DoM is not "every 7 days" — it restarts at 1 each month (fires 1,8,15,22,29,1,...); steps align to the field, not the calendar
topic::linux::cron::pitfall::step-divisibility    # `*/13` on minutes fires at 0,13,26,39,52 then jumps to 0 — a gap, because 13 doesn't divide 60; use steps that divide evenly
topic::linux::cron::pitfall::path-not-set         # relying on interactive PATH: the command works in your shell, fails in cron with "command not found" — use absolute paths or set PATH
topic::linux::cron::pitfall::bashrc-not-sourced   # cron does not source `.bashrc`/`.profile`; aliases, functions, and exported vars from them are absent
topic::linux::cron::pitfall::percent-unescaped    # unescaped `%` in a command (e.g. `date +%Y-%m-%d`) is treated as a newline and truncates the command — escape as `\%`
topic::linux::cron::pitfall::silent-output        # redirecting to `/dev/null 2>&1` hides failures; without mail or logging, a broken job is invisible for months
topic::linux::cron::pitfall::field-count-mismatch # mixing five- and six-field dialects shifts every field; a Quartz expression in a Linux crontab (or vice-versa) silently misfires or errors
topic::linux::cron::pitfall::timezone-assumption  # assuming UTC when the box is local (or the reverse); DST then shifts jobs by an hour twice a year — pin `CRON_TZ` or use UTC
topic::linux::cron::pitfall::dst-missed-double    # jobs in the 1–3am window may be skipped (spring-forward) or doubled (fall-back); schedule outside that window
topic::linux::cron::pitfall::long-job-overlap     # a job that runs longer than its interval starts overlapping itself, compounding load; guard with `flock` or a lock file
topic::linux::cron::pitfall::no-trailing-newline  # a crontab whose last line lacks a trailing newline may drop that entry on older cron — always end with a newline
topic::linux::cron::pitfall::reboot-assumed       # `@reboot` isn't universal and its timing isn't guaranteed early in boot; don't rely on it for time-critical startup work
topic::linux::cron::pitfall::run-parts-filename   # scripts in `/etc/cron.daily` with a `.` in the name (e.g. `backup.sh`) are silently skipped by run-parts — name them without extensions
topic::linux::cron::pitfall::relative-cwd         # cron's working directory is the user's HOME, not where the script lives; `cd` explicitly or use absolute paths for relative file access
```

```
topic::linux::cron::debug::crontab-guru    # crontab.guru — paste an expression to see a plain-English description and the next run times; the fastest sanity check
topic::linux::cron::debug::describe-fields # decode field-by-field before trusting an expression: name each field's value and confirm the DoM/DoW interaction
topic::linux::cron::debug::logs            # cron logs to the system log: `journalctl -u cron` (systemd) or `/var/log/syslog` / `/var/log/cron` — confirm the daemon fired the job
topic::linux::cron::debug::did-it-run      # "did it fire vs did it fail" are different questions: logs show firing; the job's own output/exit code shows success
topic::linux::cron::debug::reproduce-env   # run under cron-like env to reproduce failures: `env -i /bin/sh -c 'command'` strips inherited variables
topic::linux::cron::debug::redirect-to-log # temporarily add `>> /tmp/cron.log 2>&1` to capture stdout+stderr while diagnosing a silent job
topic::linux::cron::debug::next-run-check  # verify the NEXT scheduled time matches intent before walking away — an expression can parse cleanly yet fire on the wrong day
topic::linux::cron::debug::run-parts-test  # `run-parts --test <dir>` lists which scripts WOULD run without executing them — checks filename eligibility in cron.* dirs
```

---

## Networking Fundamentals

Configuration and the `ip` toolset. The diagnostic commands (`ping`, `dig`,
`ss`, `tcpdump`, …) live in [Networking Tools](#networking-tools).

```
topic::linux::net::interfaces             # ip link show / ip -br link — list interfaces; ens/enp (predictable names) vs eth0 (legacy)
topic::linux::net::ip-addr                # ip addr add 192.168.1.10/24 dev eth0 / ip addr del / ip -br addr — show/manage IPv4/IPv6
topic::linux::net::ip-link                # ip link set eth0 up/down / mtu 1500 / address aa:bb:... — link state and properties
topic::linux::net::ip-route               # ip route show / add 10.0.0.0/24 via 192.168.1.1 / default via ... — routing table
topic::linux::net::ip-neigh               # ip neigh — ARP/neighbor cache; arp -an (legacy); manage with ip neigh add/del
topic::linux::net::legacy-tools           # ifconfig / route / arp / netstat — deprecated but still met; replaced by ip and ss
topic::linux::net::hosts-file             # /etc/hosts — local hostname mapping; checked before DNS per nsswitch.conf
topic::linux::net::resolv-conf            # /etc/resolv.conf — nameserver, search, domain; often managed by systemd-resolved or NetworkManager
topic::linux::net::hostname               # hostname / hostnamectl set-hostname / /etc/hostname; static/transient/pretty hostnames
topic::linux::net::nmcli                  # NetworkManager CLI: nmcli connection show/up/down, device status, con add type ethernet ifname eth0
topic::linux::net::nmtui                  # nmtui — text UI for NetworkManager — quick connection edits without nmcli flags
topic::linux::net::netplan                # Ubuntu netplan: /etc/netplan/*.yaml; renders to NetworkManager or systemd-networkd; netplan apply
topic::linux::net::systemd-networkd       # /etc/systemd/network/*.network — declarative; Match section + Network section
topic::linux::net::interfaces-debian      # /etc/network/interfaces — legacy Debian/Ubuntu; ifup/ifdown; replaced by netplan on 18.04+
topic::linux::net::ifcfg-rhel             # /etc/sysconfig/network-scripts/ifcfg-eth0 — legacy RHEL; replaced by NetworkManager keyfiles
topic::linux::net::routing-multiple       # multiple default routes: ip route add ... metric N; lower metric wins
topic::linux::net::policy-routing         # ip rule add from 10.0.0.0/24 table 100 + ip route add ... table 100 — source-based routing
topic::linux::net::bonding                # NIC bonding: modes active-backup, 802.3ad (LACP), balance-rr; /etc/modprobe.d/bonding.conf
topic::linux::net::bridge                 # bridge — software switch; ip link add br0 type bridge; used by Docker, VMs, libvirt
topic::linux::net::vlan                   # 802.1Q VLAN tagging: ip link add link eth0 name eth0.10 type vlan id 10
topic::linux::net::ipv6-basics            # IPv6: 128-bit, ::1 loopback, link-local fe80::/10, SLAAC, ip -6 addr / route
topic::linux::net::dhcp-client            # dhclient / dhcpcd — DHCP client; usually invoked by NetworkManager or systemd-networkd
topic::linux::net::socat                  # socat — like nc++; bidirectional relays between addresses (TCP, UDP, UNIX, OPENSSL, EXEC)
topic::linux::net::nmap                   # nmap -sS -p 1-1000 host — TCP SYN scan; -sU UDP; -sV version detection; -O OS detection
topic::linux::net::tshark                 # tshark — terminal Wireshark; richer dissection than tcpdump; reads pcaps
topic::linux::net::ethtool                # ethtool eth0 — link speed/duplex/driver; -S NIC stats; -K offload features
topic::linux::net::tcp-ip-model           # TCP/IP basics: IP addresses and routes packets; TCP reliable stream; UDP fast datagrams; DNS names → IPs; DHCP leases addresses
topic::linux::net::devices                # switch joins hosts in one LAN; router joins networks and forwards between them; default gateway = the router for off-net traffic
topic::linux::net::ip-forward             # sysctl net.ipv4.ip_forward=1 lets the host route between interfaces (off by default); NAT/MASQUERADE rewrites source addresses
topic::linux::net::sockets                # socket = endpoint two programs exchange data through; Unix domain (same host, file path), TCP (stream, reliable), UDP (datagram, no guarantee)
```

---

## Network Services

```
topic::linux::svc::ssh::server            # OpenSSH server (sshd); /etc/ssh/sshd_config; sshd -t (syntax test); systemctl restart sshd
topic::linux::svc::ssh::hardening         # PasswordAuthentication no, PermitRootLogin no, AllowUsers, Port (obscurity not security), fail2ban
topic::linux::svc::ssh::authorized-keys   # ~/.ssh/authorized_keys grants key access; ~/.ssh 700, keys 600 — perms or sshd refuses
topic::linux::svc::dns::bind              # BIND named — authoritative + recursive DNS; /etc/named.conf, zone files; rndc reload
topic::linux::svc::dns::zone-file         # SOA, NS, A, AAAA, CNAME, MX, TXT, PTR, SRV records; $TTL, $ORIGIN; serial increments
topic::linux::svc::dns::unbound           # Unbound — recursive-only DNS resolver; lighter than BIND; /etc/unbound/unbound.conf
topic::linux::svc::dns::dnsmasq           # dnsmasq — small DNS+DHCP+TFTP; common on routers, dev environments, k8s nodes (CoreDNS upstream)
topic::linux::svc::dhcp::isc-dhcpd        # ISC dhcpd — /etc/dhcp/dhcpd.conf; subnet/range, fixed-address, option routers/domain-name-servers
topic::linux::svc::dhcp::leases           # /var/lib/dhcp/dhcpd.leases — current lease database; mac↔IP mapping
topic::linux::svc::http::apache           # Apache httpd: /etc/apache2/ (Debian) or /etc/httpd/ (RHEL); VirtualHost, mods-enabled
topic::linux::svc::http::apache-modules   # a2enmod / a2dismod (Debian); LoadModule in conf (RHEL); mod_rewrite, mod_ssl, mod_proxy
topic::linux::svc::http::tls              # TLS: ssl_certificate, ssl_certificate_key, ssl_protocols TLSv1.2 TLSv1.3, HSTS header
topic::linux::svc::http::letsencrypt      # certbot — Let's Encrypt ACME client; auto-renew via systemd timer or cron
topic::linux::svc::nfs::server            # /etc/exports: /export host(rw,sync,no_root_squash) — exportfs -ra to reload; rpcinfo
topic::linux::svc::nfs::client            # mount -t nfs4 server:/export /mnt; /etc/fstab nfs4 _netdev,nofail; showmount -e server
topic::linux::svc::nfs::versions          # NFSv3 (stateless, separate locking) vs NFSv4 (stateful, integrated, single port 2049, ID mapping)
topic::linux::svc::samba::smb-conf        # /etc/samba/smb.conf: [global], [share]; testparm checks; smbpasswd manages SMB users
topic::linux::svc::samba::shares          # path =, browseable =, writable =, valid users =, force user/group; map ACLs to POSIX
topic::linux::svc::samba::client          # smbclient -L //server -U user; mount -t cifs //server/share /mnt -o credentials=file
topic::linux::svc::ftp::vsftpd            # vsftpd — secure FTP daemon; anonymous_enable, local_enable, chroot_local_user; SFTP usually preferred
topic::linux::svc::ntp::chrony            # chronyd — modern NTP client/server; /etc/chrony/chrony.conf, chronyc sources/tracking
topic::linux::svc::ntp::timesync          # systemd-timesyncd — SNTP-only (client); chrony recommended for servers
topic::linux::svc::mail::postfix          # Postfix MTA — /etc/postfix/main.cf (myhostname, mydomain, mynetworks, relayhost), master.cf
topic::linux::svc::mail::dovecot          # Dovecot IMAP/POP3 server — /etc/dovecot/; mailbox formats Maildir vs mbox; SASL auth
topic::linux::svc::mail::aliases          # /etc/aliases — local mail redirection; newaliases after edit; root → admin@example
topic::linux::svc::ldap::openldap         # OpenLDAP slapd — /etc/ldap/; LDIF for entries; ldapsearch -x -H ldap://srv -b dc=example,dc=com
topic::linux::svc::ldap::sssd             # SSSD — System Security Services Daemon; caches LDAP/AD/Kerberos identities; /etc/sssd/sssd.conf
topic::linux::svc::squid                  # Squid — caching HTTP forward proxy; /etc/squid/squid.conf; ACLs, http_access
topic::linux::svc::haproxy                # HAProxy — TCP/HTTP load balancer; /etc/haproxy/haproxy.cfg; frontend/backend; sticky sessions
```

---

## Web Servers and Proxies

Nginx, HAProxy, Envoy, and Traefik as Linux network services: reverse
proxying, TLS termination, load balancing, health checks, caching, rate
limiting, and the Kubernetes ingress layer they implement. The `svc::http::*`
tags above hold the OS-integration surface (packages, config paths, reload);
these subtrees hold the proxy engineering itself.

### Proxy Concepts

```
topic::linux::proxy::concepts::reverse-proxy # reverse proxy: sits in front of backends, client talks to proxy not directly to service
topic::linux::proxy::concepts::forward-proxy # forward proxy: sits in front of clients, used for egress control, caching
topic::linux::proxy::concepts::l4-vs-l7   # L4 vs L7 proxy: L4 = TCP routing (fast, no HTTP awareness); L7 = HTTP routing (smart, slower)
topic::linux::proxy::concepts::tls-termination # TLS termination: decrypt at proxy, re-encrypt or plain to backend (TLS offload)
topic::linux::proxy::concepts::tls-passthrough # TLS passthrough: proxy forwards encrypted TCP, no inspection — L4 only
topic::linux::proxy::concepts::sni-routing # SNI routing: route based on TLS hostname before decryption
topic::linux::proxy::concepts::connection-pool # connection pool to upstream: proxy maintains persistent connections, amortizes handshake
topic::linux::proxy::concepts::health-checks # upstream health checks: active (HTTP probe) and passive (error rate) — remove bad backends
topic::linux::proxy::concepts::sidecar    # sidecar proxy: per-pod proxy in service mesh, intercepts all traffic transparently
```

---

### Nginx — Core

```
topic::linux::proxy::nginx::architecture  # Nginx architecture: master process + worker processes, event-driven, epoll
topic::linux::proxy::nginx::config-structure # config structure: nginx.conf, http block, server block, location block, directives
topic::linux::proxy::nginx::server-block  # server block: virtual host, listen port, server_name, root, index
topic::linux::proxy::nginx::location-block # location block: match URI, exact (=), prefix (^~), regex (~, ~*)
topic::linux::proxy::nginx::location-priority # location priority order: = > ^~ > ~ (case-sensitive) > ~* > longest prefix
topic::linux::proxy::nginx::variables     # Nginx variables: $host, $uri, $args, $remote_addr, $request_method
topic::linux::proxy::nginx::logging       # access log: log_format, combined format, custom JSON logging
topic::linux::proxy::nginx::reload        # nginx -s reload: graceful reload of config without downtime
```

---

### Nginx — Reverse Proxy and Load Balancing

```
topic::linux::proxy::nginx::proxy-pass    # proxy_pass: forward request to upstream URL, rewrites path
topic::linux::proxy::nginx::upstream      # upstream block: define backend pool, member servers, weight, max_fails
topic::linux::proxy::nginx::lb-algorithms # load balancing: round-robin (default), least_conn, ip_hash, hash, random
topic::linux::proxy::nginx::proxy-headers # proxy headers: proxy_set_header Host, X-Real-IP, X-Forwarded-For, X-Forwarded-Proto
topic::linux::proxy::nginx::timeouts      # proxy timeouts: proxy_connect_timeout, proxy_read_timeout, proxy_send_timeout
topic::linux::proxy::nginx::buffering     # proxy buffering: proxy_buffering on/off, affects streaming responses (SSE, chunked)
topic::linux::proxy::nginx::keepalive-upstream # keepalive connections to upstream: keepalive directive in upstream block
```

---

### Nginx — TLS and Security

```
topic::linux::proxy::nginx::ssl-termination # SSL/TLS termination: ssl_certificate, ssl_certificate_key, listen 443 ssl
topic::linux::proxy::nginx::ssl-protocols # SSL protocols: ssl_protocols TLSv1.2 TLSv1.3 — disable old versions
topic::linux::proxy::nginx::ssl-ciphers   # cipher configuration: ssl_ciphers, ssl_prefer_server_ciphers — follow Mozilla guide
topic::linux::proxy::nginx::hsts          # HSTS header: add_header Strict-Transport-Security "max-age=31536000"
topic::linux::proxy::nginx::http-to-https # HTTP→HTTPS redirect: return 301 https://$host$request_uri in HTTP server block
topic::linux::proxy::nginx::auth-basic    # Basic Auth: auth_basic, auth_basic_user_file — for internal tools
topic::linux::proxy::nginx::allow-deny    # IP allowlist/denylist: allow/deny directives, deny all as last rule
```

---

### Nginx — Caching and Performance

```
topic::linux::proxy::nginx::proxy-cache   # proxy cache: proxy_cache_path, proxy_cache_key, cache hot responses
topic::linux::proxy::nginx::cache-control # cache control: proxy_cache_valid, respect upstream Cache-Control header
topic::linux::proxy::nginx::static-serving # static file serving: root/alias directives, efficient for assets
topic::linux::proxy::nginx::gzip          # gzip compression: gzip on, gzip_types, gzip_min_length — reduce transfer size
topic::linux::proxy::nginx::sendfile      # sendfile on: zero-copy file transfer, kernel sendfile() call — static assets
topic::linux::proxy::nginx::worker-tuning # worker tuning: worker_processes auto, worker_connections, ulimit for fd
```

---

### Nginx — Rate Limiting

```
topic::linux::proxy::nginx::limit-req     # limit_req_zone: define zone (memory + key), limit_req sets rate and burst
topic::linux::proxy::nginx::limit-conn    # limit_conn_zone: limit concurrent connections per key
topic::linux::proxy::nginx::rate-limit-keys # rate limit by key: $binary_remote_addr (IP), $http_x_api_key (API key)
topic::linux::proxy::nginx::burst         # burst parameter: allow short bursts above limit, nodelay for immediate service
```

---

### HAProxy

```
topic::linux::proxy::haproxy::architecture # HAProxy: event-driven C proxy, extremely high performance L4/L7 load balancer
topic::linux::proxy::haproxy::config-sections # config sections: global, defaults, frontend, backend, listen
topic::linux::proxy::haproxy::frontend-backend # frontend: bind port, select backend by ACL; backend: server pool, algorithm
topic::linux::proxy::haproxy::acl         # ACLs: match on header, path, method, IP — route to different backends
topic::linux::proxy::haproxy::health-checks # health checks: option httpchk, check interval, rise/fall thresholds
topic::linux::proxy::haproxy::stats       # stats page: built-in HTTP stats, enable for operational visibility
topic::linux::proxy::haproxy::stick-table # stick table: per-IP/session state, rate limiting, connection tracking
topic::linux::proxy::haproxy::vs-nginx    # HAProxy vs Nginx: HAProxy = pure load balancer, better L4; Nginx = web server + proxy
```

---

### Envoy

```
topic::linux::proxy::envoy::architecture  # Envoy: L7 proxy written in C++, built for service meshes, dynamic config
topic::linux::proxy::envoy::xds-api       # xDS API: dynamic discovery (LDS, RDS, CDS, EDS) — control plane pushes config
topic::linux::proxy::envoy::listeners-clusters # listeners (inbound) + clusters (upstream backends) — core Envoy model
topic::linux::proxy::envoy::filters       # HTTP filter chain: extensible, built-in (router, rate limit, auth, gRPC-JSON)
topic::linux::proxy::envoy::observability # built-in observability: metrics (Prometheus), traces (Zipkin/Jaeger), access logs
topic::linux::proxy::envoy::circuit-breaker # circuit breaker: outlier detection, max connections, max pending requests
topic::linux::proxy::envoy::retry         # retry policy: max retries, retry-on conditions, per-try timeout
topic::linux::proxy::envoy::istio         # Istio uses Envoy: data plane = Envoy sidecars, control plane = istiod
```

---

### Traefik

```
topic::linux::proxy::traefik::concepts    # Traefik: cloud-native reverse proxy with automatic service discovery
topic::linux::proxy::traefik::entrypoints # entrypoints: ports (80/443), define what Traefik listens on
topic::linux::proxy::traefik::routers     # routers: match incoming requests (Host, PathPrefix, Headers), route to service
topic::linux::proxy::traefik::services    # services: load balancing config, backend servers, health checks
topic::linux::proxy::traefik::middlewares # middlewares: strip prefix, add headers, rate limit, auth, retry — composable
topic::linux::proxy::traefik::providers   # providers: Docker (label-based), Kubernetes (Ingress/CRD), file, Consul
topic::linux::proxy::traefik::tls-acme    # automatic TLS: Let's Encrypt via ACME, auto-renew, zero-config HTTPS
topic::linux::proxy::traefik::vs-nginx    # Traefik vs Nginx: Traefik = dynamic config via labels; Nginx = static config, more control
```

---

### Ingress Controllers in Kubernetes

```
topic::linux::proxy::k8s-ingress::concepts # Ingress: K8s API for L7 routing rules, requires Ingress Controller to implement
topic::linux::proxy::k8s-ingress::nginx-controller # Nginx Ingress Controller: most popular, annotations for configuration
topic::linux::proxy::k8s-ingress::traefik-controller # Traefik as Ingress Controller: Kubernetes provider, IngressRoute CRD
topic::linux::proxy::k8s-ingress::gateway-api # Gateway API: successor to Ingress, HTTPRoute/GatewayClass — more expressive
topic::linux::proxy::k8s-ingress::cert-manager # cert-manager: automate TLS cert issuance (Let's Encrypt) for Ingress
topic::linux::proxy::k8s-ingress::annotations # Nginx annotations: nginx.ingress.kubernetes.io/* — proxy timeouts, rate limits, rewrite
```

---

## Security and Hardening

The `openssl` command has its own full subtree (keys, CSRs, CA workflow,
`s_client`) — see [OpenSSL](#openssl).

```
topic::linux::sec::firewall::iptables     # iptables -L -n -v; chains INPUT/OUTPUT/FORWARD; tables filter/nat/mangle/raw; -j ACCEPT/DROP/REJECT
topic::linux::sec::firewall::iptables-rules # iptables -A INPUT -p tcp --dport 22 -j ACCEPT; -A append, -I insert, -D delete
topic::linux::sec::firewall::iptables-nat # iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE — SNAT/MASQUERADE for outgoing
topic::linux::sec::firewall::iptables-save # iptables-save > /etc/iptables/rules.v4; iptables-restore < file — persist rules across reboot
topic::linux::sec::firewall::nftables     # nft list ruleset; tables (ip/ip6/inet/arp/bridge); chains with hook and priority; sets/maps
topic::linux::sec::firewall::nftables-syntax # nft add rule inet filter input tcp dport {22,80,443} accept — modern, atomic, set-based
topic::linux::sec::firewall::firewalld    # firewalld (RHEL) — zones (public, internal, trusted); firewall-cmd --add-service=https --permanent
topic::linux::sec::firewall::ufw          # ufw (Ubuntu) — simple iptables wrapper; ufw allow 22, ufw default deny incoming, ufw status verbose
topic::linux::sec::tcp-wrappers           # /etc/hosts.allow, /etc/hosts.deny — libwrap; mostly deprecated
topic::linux::sec::selinux::concepts      # SELinux — MAC; subject (process) accesses object (file) with permitted action per policy
topic::linux::sec::selinux::modes         # enforcing (block + log), permissive (log only), disabled; setenforce 0/1; /etc/selinux/config
topic::linux::sec::selinux::contexts      # ls -Z, ps -Z — show contexts: user:role:type:level; the TYPE matters most (TE)
topic::linux::sec::selinux::chcon-restorecon # chcon -t httpd_sys_content_t /web (temp); restorecon -Rv /web (restore from policy default)
topic::linux::sec::selinux::semanage      # semanage fcontext -a -t httpd_sys_content_t '/web(/.*)?' — persistent context rule
topic::linux::sec::selinux::booleans      # getsebool -a / setsebool -P name on — runtime policy toggles (httpd_can_network_connect, etc.)
topic::linux::sec::selinux::audit2allow   # ausearch -m avc -ts recent | audit2allow -M mymod && semodule -i mymod.pp — policy from denial logs
topic::linux::sec::apparmor::concepts     # AppArmor — path-based MAC (vs SELinux label-based); profiles in /etc/apparmor.d/
topic::linux::sec::apparmor::modes        # enforce (block), complain (log only), disable; aa-status, aa-enforce / aa-complain
topic::linux::sec::apparmor::profiles     # profile /usr/bin/foo { capabilities, file paths with permissions, network, signal rules }
topic::linux::sec::audit::auditd          # auditd — kernel audit framework; /etc/audit/audit.rules; ausearch -k key; aureport summary
topic::linux::sec::audit::rules           # auditctl -w /etc/passwd -p wa -k passwd-watch — watch file, perms w(rite) a(ttribute), tag with key
topic::linux::sec::fail2ban               # fail2ban — parses log files for auth failures and bans source IP via iptables; jails per service
topic::linux::sec::crypto::gpg            # gpg --gen-key, --list-keys, --encrypt -r user file, --decrypt, --sign, --verify; web of trust
topic::linux::sec::crypto::gpg-keys       # gpg --export-secret-keys, --import; ~/.gnupg/ keyring; pubring.kbx, private-keys-v1.d/
topic::linux::sec::crypto::hashing        # sha256sum / md5sum / b2sum file; -c check file with hashes; integrity not authenticity
topic::linux::sec::pki::ca-store          # /etc/ssl/certs (Debian), /etc/pki/ca-trust/source/anchors (RHEL); update-ca-certificates / update-ca-trust
topic::linux::sec::pki::self-signed       # CA → CSR → signed cert chain; intermediate CAs; chain order in PEM matters for servers
topic::linux::sec::ipsec::strongswan      # strongSwan — IKEv2 IPsec; /etc/swanctl/swanctl.conf; site-to-site and roadwarrior
topic::linux::sec::vpn::openvpn           # OpenVPN — TLS-based VPN; server/client .conf; PKI with easy-rsa; UDP 1194 typical
topic::linux::sec::vpn::wireguard         # WireGuard — modern, kernel-space, fast; wg-quick up wg0; /etc/wireguard/wg0.conf
topic::linux::sec::container-isolation    # namespaces (pid/net/mnt/user/uts/ipc/cgroup) + cgroups + seccomp + capabilities — container security primitives
topic::linux::sec::capabilities           # POSIX capabilities split root into ~40 caps; getcap/setcap; setcap cap_net_bind_service=+ep binary
topic::linux::sec::seccomp                # seccomp — syscall filtering via BPF; default profile blocks ~50 dangerous syscalls in Docker
topic::linux::sec::password-aging         # /etc/login.defs PASS_MAX_DAYS, PASS_MIN_DAYS, PASS_WARN_AGE; chage -E expire-date user
topic::linux::sec::sudo-logging           # sudo logs to syslog; auth.log / secure; sudoreplay for I/O logs (LOG_INPUT, LOG_OUTPUT in sudoers)
topic::linux::sec::lynis                  # Lynis — security auditing tool; lynis audit system; reports hardening recommendations
topic::linux::sec::aide                   # AIDE — file integrity monitor; aide --init (baseline); aide --check (compare); detect tampering
topic::linux::sec::rootkit-hunters        # rkhunter, chkrootkit — scan for known rootkit signatures; run periodically
topic::linux::sec::entropy                # pwgen — password generator; haveged/rngd — entropy daemons for headless systems
```

---

## Virtualization and Containers

```
topic::linux::virt::types                 # full virt (KVM/QEMU/VMware), paravirt (Xen PV), OS virt (LXC, Docker), HW-assisted (VT-x/AMD-V)
topic::linux::virt::kvm                   # KVM — kernel virt module turns Linux into a Type 1 hypervisor; requires VMX/SVM CPU
topic::linux::virt::qemu                  # QEMU — emulator + KVM accelerator; qemu-system-x86_64 -enable-kvm -m 2G -drive file=disk.qcow2
topic::linux::virt::libvirt               # libvirt — abstraction layer over KVM/QEMU/Xen/LXC; libvirtd; virsh CLI; XML domain definitions
topic::linux::virt::virsh                 # virsh list / start / shutdown / dumpxml / edit / migrate / snapshot — libvirt CLI
topic::linux::virt::virt-install          # virt-install --name vm --memory 2048 --vcpus 2 --disk size=20 --cdrom iso — provision VM
topic::linux::virt::virt-manager          # virt-manager — GTK GUI for libvirt; remote management over SSH
topic::linux::virt::disk-formats          # qcow2 (sparse, snapshots), raw (bare LBA, performance), vmdk (VMware), vdi (VirtualBox)
topic::linux::virt::cloud-init            # cloud-init — runs on first boot in cloud images; reads user-data + meta-data; sets hostname, users, SSH keys
topic::linux::virt::cloud-init-yaml       # #cloud-config YAML: users, packages, runcmd, write_files, ssh_authorized_keys
topic::linux::virt::xen                   # Xen — dom0 (privileged) + domU (guests); paravirt (PV) and HVM modes; xl toolstack
topic::linux::virt::vmware-vbox           # VMware Workstation/ESXi, VirtualBox — type 2 (hosted) hypervisors; common on desktop
topic::linux::cont::lxc-lxd               # LXC — OS-level containers (full distro userspace); LXD — modern management layer atop LXC
topic::linux::cont::docker-engine         # Docker engine = dockerd + containerd + runc; rootful by default; rootless mode available (see docker.md)
topic::linux::cont::podman                # Podman — daemonless, rootless, Docker-compatible CLI; systemd-friendly (see podman.md)
topic::linux::cont::buildah-skopeo        # Buildah — build OCI images without daemon; Skopeo — copy/inspect images between registries
topic::linux::cont::cri-o                 # CRI-O — Kubernetes-specific container runtime; thin layer over runc/crun
topic::linux::cont::oci-runtime           # OCI Runtime Spec — runc, crun (C, faster); spawns container process from bundle
topic::linux::cont::oci-image             # OCI Image Spec — manifest + config + layer tarballs; portable across runtimes
topic::linux::cont::namespaces            # CLONE_NEWNS/PID/NET/UTS/IPC/USER/CGROUP — isolation primitives; unshare(1) to exercise
topic::linux::cont::cgroups               # cgroups v2 (unified) — cpu, memory, io, pids controllers; /sys/fs/cgroup/...
topic::linux::cont::rootless              # rootless containers via user namespaces — uid_map/gid_map; subuid/subgid in /etc; no kernel root
topic::linux::cont::container-storage     # overlay2 default; vfs (compat), btrfs, zfs storage drivers; layer = directory diff
```

---

## High Availability and Clustering

```
topic::linux::ha::concepts                # HA goals: minimize downtime; mechanisms: failover, fencing/STONITH, shared/replicated storage
topic::linux::ha::pacemaker               # Pacemaker — cluster resource manager; resources (primitive/group/clone); constraints (location/order/colocation)
topic::linux::ha::corosync                # Corosync — cluster messaging layer (totem protocol); /etc/corosync/corosync.conf; quorum decisions
topic::linux::ha::pcs                     # pcs (RHEL) — Pacemaker/Corosync CLI; pcs cluster setup, pcs resource create, pcs status
topic::linux::ha::crmsh                   # crmsh (SUSE) — alternative cluster CLI; crm configure show, crm status
topic::linux::ha::stonith                 # STONITH = Shoot The Other Node In The Head — fencing prevents split-brain via power/IPMI
topic::linux::ha::quorum                  # quorum = majority; with N nodes need ⌊N/2⌋+1; even counts need qdevice/qnetd for tiebreaker
topic::linux::ha::drbd                    # DRBD — block-level replication (network RAID 1); primary/secondary or dual-primary
topic::linux::ha::drbd-config             # /etc/drbd.d/<resource>.res; drbdadm create-md/up/primary; cat /proc/drbd or drbdadm status
topic::linux::ha::keepalived              # keepalived — VRRP for floating IP failover; lightweight alternative to Pacemaker
topic::linux::ha::cluster-fs::gfs2        # GFS2 — Red Hat cluster filesystem; requires dlm + corosync; concurrent mounts
topic::linux::ha::cluster-fs::ocfs2       # OCFS2 — Oracle cluster filesystem; o2cb stack; similar concurrent-mount semantics to GFS2
topic::linux::ha::cluster-lvm             # clvmd / lvmlockd — cluster-aware LVM so multiple nodes coordinate volume metadata changes
topic::linux::ha::distributed::ceph       # Ceph — distributed object/block/file storage; RADOS, MON/OSD/MDS, RBD, CephFS, S3 (RGW)
topic::linux::ha::distributed::glusterfs  # GlusterFS — userspace distributed filesystem; bricks, volumes (distributed/replicated/dispersed)
```

---

## Performance and Troubleshooting

```
topic::linux::perf::load-avg              # uptime / w / cat /proc/loadavg — 1/5/15 min run-queue avg; per-core relative
topic::linux::perf::top-summary           # top: load avg, tasks, %Cpu(s) (us/sy/ni/id/wa/hi/si/st), Mem, Swap — read first
topic::linux::perf::vmstat                # vmstat 1 — procs (r b), memory, swap (si so), io (bi bo), system (in cs), cpu (us sy id wa st)
topic::linux::perf::iostat                # iostat -xz 1 — per-device: %util, await, r/s w/s — disk saturation
topic::linux::perf::mpstat                # mpstat -P ALL 1 — per-CPU utilization; spot single-thread bottlenecks invisible in top average
topic::linux::perf::sar                   # sysstat sar — historical metrics; /var/log/sysstat/; sar -u (cpu), -r (mem), -d (disk), -n DEV
topic::linux::perf::free                  # free -h — total/used/free/shared/buff/cache/available; "available" is the realistic free
topic::linux::perf::cache-vs-free         # Linux uses free RAM as page cache aggressively — high "used" with low "available" is the real warning
topic::linux::perf::pidstat               # pidstat -d 1 (I/O per process); -u (CPU); -r (memory) — sysstat companion to top for per-PID
topic::linux::perf::iotop                 # iotop -oPa — per-process I/O bandwidth; helps find disk-heavy offender
topic::linux::perf::nethogs-iftop         # nethogs eth0 — per-process bandwidth; iftop -i eth0 — per-flow top-like view
topic::linux::perf::perf-tool             # perf top / perf record + report — CPU profiling with kernel symbols; flamegraph input
topic::linux::perf::oom-killer            # OOM killer chooses victim by oom_score; check dmesg | grep -i 'killed process'; oom_score_adj tunable
topic::linux::perf::swappiness            # vm.swappiness 0-100 (default 60); lower → prefer dropping caches over swapping
topic::linux::perf::ulimit                # ulimit -a — current; -n (open files), -u (processes); /etc/security/limits.conf for persistence
topic::linux::perf::nproc                 # nproc — number of available CPUs (respects cgroup affinity); use in scripts: make -j$(nproc)
topic::linux::tshoot::no-boot             # boot failure: edit GRUB → kernel cmdline single/rescue.target; chroot from live media if rootfs intact
topic::linux::tshoot::disk-full           # df / du -sh /* / ncdu — find where space went; common culprits: /var/log, /tmp, /var/lib/docker
topic::linux::tshoot::inode-full          # df -i — out of inodes despite free space; usually millions of tiny files in /tmp or mail spool
topic::linux::tshoot::deleted-file-space  # lsof | grep deleted — process holding open deleted file; kill or restart to reclaim space
topic::linux::tshoot::dns-fail            # /etc/resolv.conf empty/wrong, systemd-resolved down, firewall blocks 53 — diagnose with dig
topic::linux::tshoot::service-fail        # systemctl status / journalctl -u service -e — start failure usually shown in last 20 lines
topic::linux::tshoot::high-load-low-cpu   # iowait dominates → disk bound; vmstat 'wa' column; iostat -xz to find the blocked device
topic::linux::tshoot::permission-denied   # ls -la, getfacl, ls -Z (SELinux), namei -l /path (walks each dir checking perms)
topic::linux::tshoot::port-in-use         # bind: address already in use → ss -tulpn | grep :PORT, then fuser -k or fix the service
```

---

## Backup and Recovery

Strategy and dedicated backup tools; `tar` and `rsync` as commands live in
[Archives and Compression](#archives-and-compression) and [Networking Tools](#networking-tools).

```
topic::linux::backup::strategy-tar-rsync  # tar for point-in-time archives, rsync -aHAX --delete for mirrors — the two primitives
topic::linux::backup::dd-image            # dd if=/dev/sda of=backup.img bs=4M status=progress conv=fsync — block-level full disk image
topic::linux::backup::dump-restore        # dump -0u -f /backup/full.dump /dev/sda1 — ext-only; levels 0–9 for incrementals; restore -i
topic::linux::backup::borg                # BorgBackup — deduplicating, encrypted, compressed; borg init / create / list / extract / prune
topic::linux::backup::restic              # restic — modern dedup backup; backend agnostic (S3, B2, SFTP); restic backup / snapshots / restore
topic::linux::backup::snapshots-btrfs     # btrfs subvolume snapshot src dst — instant CoW snapshot; send/receive for incremental remote
topic::linux::backup::snapshots-zfs       # zfs snapshot pool/dataset@name; zfs send | zfs recv for replication
topic::linux::backup::lvm-snap-backup     # lvcreate -s of LV → mount snapshot → tar → release snapshot — consistent backup of live FS
topic::linux::backup::3-2-1-rule          # 3 copies, 2 media types, 1 offsite — minimum for production backup strategy
topic::linux::recovery::single-user       # boot to runlevel 1 / rescue.target — root shell with minimal services; for fsck/passwd reset
topic::linux::recovery::reset-root-pw     # boot with init=/bin/bash or systemd.unit=rescue.target; passwd; touch /.autorelabel (SELinux); reboot
topic::linux::recovery::chroot-rescue     # boot live USB → mount /dev/sdaN /mnt → mount --bind /dev /proc /sys → chroot /mnt → fix → exit
topic::linux::recovery::grub-reinstall    # chroot from rescue + grub-install /dev/sda + update-grub (or grub2-mkconfig -o /boot/grub2/grub.cfg)
topic::linux::recovery::initramfs-rebuild # update-initramfs -u (Debian) / dracut -f (RHEL) — rebuild after driver/kernel changes
```

---

## Viewing and Paging

```
topic::linux::cat::basics                 # cat file(s) — concatenate to stdout; cat > file heredoc-style quick write; - reads stdin
topic::linux::cat::flag                   # leaves: ::flag::number (-n line numbers), ::flag::show-all (-A reveal tabs/CR/EOL), ::flag::squeeze (-s)
topic::linux::cat::uuoc                   # useless use of cat: cat f | grep x → grep x f; matters for readability, rarely for speed
topic::linux::cat::tac-rev                # tac — reverse line order; rev — reverse characters within each line; cat's mirror twins
topic::linux::less::navigate              # Space/b page, g/G start/end, NG go to line N, q quit; less is the default pager for man/journalctl
topic::linux::less::search                # /pattern forward, ?pattern backward, n/N repeat; & pattern shows only matching lines (filter mode)
topic::linux::less::follow                # F — follow like tail -f from inside less; Ctrl-C to stop following, F to resume
topic::linux::less::flag                  # leaves: ::flag::raw-color (-R ANSI colors), ::flag::chop (-S no wrap), ::flag::line-numbers (-N), ::flag::ignore-case (-i), ::flag::no-init (-X)
topic::linux::less::env                   # LESS env var for default flags; PAGER/MANPAGER select less system-wide
topic::linux::less::to-editor             # v inside less — open current file at current line in $EDITOR
topic::linux::bat::what                   # bat — cat clone: syntax highlighting, git diff markers, line numbers, automatic paging
topic::linux::bat::plain                  # bat -pp / --style=plain — plain cat-compatible output for pipes and scripts
topic::linux::bat::integration            # bat as MANPAGER, fzf --preview 'bat --color=always {}', batdiff/batgrep extras
topic::linux::head::lines                 # head -n 20 file — first 20 lines (default 10); head -n -5 = all but last 5 (GNU)
topic::linux::head::bytes                 # head -c 100 — first N bytes; useful for sampling binary or truncating output
topic::linux::head::multiple              # multiple files get ==> file <== headers; -q suppresses, -v forces
topic::linux::tail::lines                 # tail -n 20 file — last 20 lines; tail -n +K — from line K to end (note the +)
topic::linux::tail::follow                # tail -f — follow appended data; the classic log-watching tool
topic::linux::tail::follow-rotate         # tail -F = --follow=name --retry — survives logrotate recreating the file; use for logs
topic::linux::tail::pid                   # tail -f --pid=PID — stop following when process PID dies; pair log watch with a job
topic::linux::tree::depth                 # tree -L 2 — limit depth; the default unbounded tree is rarely what you want
topic::linux::tree::filter                # -d dirs only, -a include hidden, -I 'node_modules|.git' exclude pattern, --gitignore (v2+)
topic::linux::tree::output                # -h human sizes, -F classify (/ for dirs), -J JSON, --dirsfirst; documentation snippets
topic::linux::ls::usage                   # ls [opts] [path] — list directory contents; everyday combos ls -la, ls -lh, ls -ltr
topic::linux::ls::long-format             # ls -l fields: perms, link count, owner, group, size, mtime, name; first char = file type
topic::linux::ls::flag                    # leaves: ::flag::all (-a/-A dotfiles), ::flag::human (-h), ::flag::sort-time (-t), ::flag::sort-size (-S), ::flag::reverse (-r), ::flag::one (-1)
topic::linux::ls::dirs-inodes             # ls -d */ — the directories themselves (not contents); ls -i — inode numbers
topic::linux::ls::recursive               # ls -R — recursive listing; usually find or tree is the better tool
topic::linux::ls::color-classify          # --color=auto and -F — type at a glance; LS_COLORS/dircolors customization
topic::linux::pwd::usage                  # pwd — print the working directory; -P resolves symlinks to the physical path, -L (default) keeps them
topic::linux::cd::usage                   # cd dir — change directory (builtin); cd alone or cd ~ goes home; cd - returns to $OLDPWD; cd .. goes up one level
topic::linux::ls::parsing-hazard          # never parse ls output in scripts — filenames may contain spaces/newlines; use glob or find -print0
topic::linux::eza::what                   # eza (exa successor) — modern ls: colors, git status column, tree mode, icons
topic::linux::eza::git                    # eza -l --git — per-file git modified/staged markers in the listing
topic::linux::eza::tree                   # eza --tree --level=2 — built-in tree view; replaces ls -R and tree for quick looks
topic::linux::eza::vs-ls                  # eza differences: sane defaults, no -1 needed in pipes? it detects TTY; not POSIX — scripts still use ls/find
```

---

## Searching

```
topic::linux::ripgrep::what               # rg — recursive grep, gitignore-aware, skips binaries/hidden by default, parallel, very fast
topic::linux::ripgrep::defaults           # what rg skips silently: .gitignore matches, hidden files (-. / --hidden), binaries (-a); --no-ignore to see all
topic::linux::ripgrep::flag               # leaves: ::flag::type (-t py), ::flag::glob (-g '*.conf'), ::flag::files-with-matches (-l), ::flag::context (-C), ::flag::word (-w)
topic::linux::ripgrep::replace            # rg 'pat' -r 'repl' — display-only replacement (rg never edits files; pipe to sed for that)
topic::linux::ripgrep::vs-grep            # rg vs grep: rg wins on trees and defaults; grep wins in pipes, POSIX portability, and availability
topic::linux::ag::what                    # ag (the silver searcher) — pre-ripgrep code search; .ignore support; mostly superseded by rg
topic::linux::ack::what                   # ack — Perl-based programmer's grep; --type filters; historical; rg/ag replaced it
topic::linux::find::tests                 # leaves: ::tests::name (-name/-iname glob), ::tests::type (-type f/d/l), ::tests::mtime (-mtime -7 / -mmin -30), ::tests::size (-size +100M), ::tests::perm (-perm -4000), ::tests::user (-user/-nouser)
topic::linux::find::actions               # leaves: ::actions::exec ({} \; per file vs {} + batched), ::actions::delete (-delete — order matters, after tests!), ::actions::print0
topic::linux::find::logic                 # -a AND (implicit), -o OR, ! NOT, parentheses \( \) — and -prune to skip subtrees (.git)
topic::linux::find::depth                 # -maxdepth 1 (this dir only), -mindepth, -depth (post-order); -maxdepth must come first
topic::linux::find::xargs-pairing         # find ... -print0 | xargs -0 cmd — the null-safe bulk pipeline; or -exec {} + for built-in batching
topic::linux::find::recipe                # leaves: ::recipe::cleanup-old (-mtime +30 -delete), ::recipe::suid-audit (-perm -4000), ::recipe::empty (-empty), ::recipe::newer (-newer ref)
topic::linux::fd::what                    # fd — modern find: regex by default, gitignore-aware, colored, fast; fd PATTERN [path]
topic::linux::fd::flag                    # leaves: ::flag::extension (-e md), ::flag::type (-t f/d), ::flag::hidden (-H), ::flag::no-ignore (-I), ::flag::exec (-x cmd {})
topic::linux::fd::vs-find                 # fd for interactive speed; find for POSIX scripts, complex logic (-prune, -newer), guaranteed presence
topic::linux::locate::db                  # locate/plocate query a prebuilt index — instant but stale; updatedb refreshes (cron/timer)
topic::linux::locate::usage               # locate -i pattern (case-insensitive substring of full path); -r regex; --existing filter deleted
topic::linux::locate::vs-find             # locate = fast filename lookup across whole FS; find = live, attribute-aware, scoped search
```

---

## grep

POSIX grep, GNU extensions, the BRE/ERE/PCRE flavors, all flag groups,
recursive search, performance, and pipeline patterns. Regex *theory*
lives in `regex.md`; this subtree holds grep-specific behavior.

### Mental Model

```
topic::linux::grep::model::line-oriented  # grep operates on lines: reads stdin or files line by line, prints matching lines
topic::linux::grep::model::exit-codes     # exit 0 = match found; exit 1 = no match; exit 2 = error — critical for scripts
topic::linux::grep::model::stdin-files    # no file arg → reads stdin; one or more files → reads files; mix supported
topic::linux::grep::model::pattern-vs-file # -e pattern or positional arg; -f file reads patterns from file (one per line)
topic::linux::grep::model::bre-default    # grep default is BRE; -E for ERE; -P for PCRE; -F for fixed string
```

---

### Basic Invocation

```
topic::linux::grep::invoke::basic         # grep 'pattern' file — simplest form; quotes protect pattern from shell
topic::linux::grep::invoke::multiple-files # grep 'pat' file1 file2 — prefixes each match with filename automatically
topic::linux::grep::invoke::stdin         # cat file | grep 'pat' — or grep 'pat' < file — stdin invocation
topic::linux::grep::invoke::multiple-patterns # grep -e 'pat1' -e 'pat2' file — multiple -e flags; OR semantics
topic::linux::grep::invoke::pattern-file  # grep -f patterns.txt file — read patterns from file, one per line
topic::linux::grep::invoke::egrep-fgrep   # egrep = grep -E; fgrep = grep -F — historical aliases, still portable
```

---

### Regex Flavors

```
topic::linux::grep::flavour::bre          # BRE (Basic): default; + ? | ( ) { } must be escaped: \+ \? \| \( \) \{ \}
topic::linux::grep::flavour::ere          # ERE (Extended): -E flag; +  ? | ( ) { } are metacharacters without escaping
topic::linux::grep::flavour::pcre         # PCRE: -P flag (GNU grep only); enables \d \w \s lookahead lookahead etc.
topic::linux::grep::flavour::fixed        # Fixed string: -F flag; no regex — fastest, pattern treated as literal
topic::linux::grep::flavour::bre-vs-ere   # BRE gotcha: \+ not + for one-or-more; ERE: + works directly — common mistake
```

---

### Basic Regular Expressions (BRE)

```
topic::linux::grep::bre::dot              # . matches any single character except newline
topic::linux::grep::bre::star             # * zero or more of preceding; .* matches anything
topic::linux::grep::bre::anchors          # ^ start of line anchor; $ end of line anchor
topic::linux::grep::bre::char-class       # [abc] any of a, b, c; [a-z] range; [^abc] negated class
topic::linux::grep::bre::posix-classes    # [:alpha:] [:digit:] [:alnum:] [:space:] [:upper:] [:lower:] inside []
topic::linux::grep::bre::escaped-group    # \( \) grouping in BRE; \1 \2 backreferences
topic::linux::grep::bre::escaped-repeat   # \{n\} \{n,\} \{n,m\} — repeat quantifiers in BRE
topic::linux::grep::bre::word-boundary    # \b word boundary (GNU extension); \< word start; \> word end
topic::linux::grep::bre::escaped-plus-question # \+ one or more (GNU BRE extension); \? zero or one
topic::linux::grep::bre::alternation      # \| alternation in GNU BRE: foo\|bar matches foo or bar
```

---

### Extended Regular Expressions (ERE)

```
topic::linux::grep::ere::quantifiers      # + one or more; ? zero or one; * zero or more — no escaping needed
topic::linux::grep::ere::grouping         # ( ) grouping; | alternation — no backslash needed
topic::linux::grep::ere::repeat           # {n} {n,} {n,m} — repeat counts without escaping
topic::linux::grep::ere::alternation      # foo|bar — alternation; (foo|bar)baz — grouped alternation
topic::linux::grep::ere::anchors          # ^ and $ same as BRE; \b word boundary still works
topic::linux::grep::ere::char-class       # [abc] [^abc] [a-z] [:alpha:] — same as BRE char classes
topic::linux::grep::ere::backreference    # \1 \2 still work in ERE for captured group back-references
```

---

### Perl-Compatible Regular Expressions (PCRE)

```
topic::linux::grep::pcre::shorthand-classes # \d digit; \D non-digit; \w word char [a-zA-Z0-9_]; \W non-word; \s whitespace
topic::linux::grep::pcre::lookahead       # (?=pattern) positive lookahead; (?!pattern) negative lookahead
topic::linux::grep::pcre::lookbehind      # (?<=pattern) positive lookbehind; (?<!pattern) negative lookbehind
topic::linux::grep::pcre::non-greedy      # *? +? ?? — non-greedy quantifiers (minimal match)
topic::linux::grep::pcre::named-group     # (?P<name>pattern) named capture group; \k<name> backreference
topic::linux::grep::pcre::inline-flags    # (?i) case-insensitive inline; (?m) multiline; (?s) dot matches newline
topic::linux::grep::pcre::pcre2           # -P uses PCRE2 on newer GNU grep; subtle differences from PCRE1
```

---

### Matching and Selection Flags

```
topic::linux::grep::flag::ignore-case     # -i / --ignore-case — case-insensitive matching
topic::linux::grep::flag::invert          # -v / --invert-match — print non-matching lines
topic::linux::grep::flag::word            # -w / --word-regexp — match whole words only (wraps in \b...\b)
topic::linux::grep::flag::line            # -x / --line-regexp — match whole line only (anchors ^ and $)
topic::linux::grep::flag::fixed           # -F / --fixed-strings — literal string, no regex interpretation
topic::linux::grep::flag::count           # -c / --count — print count of matching lines per file, not lines
topic::linux::grep::flag::max-count       # -m N / --max-count=N — stop after N matches per file
topic::linux::grep::flag::quiet           # -q / --quiet / --silent — no output; use exit code only (fastest)
topic::linux::grep::flag::null-data       # -z / --null-data — treat input as NUL-delimited records, not newlines
```

---

### Output Control Flags

```
topic::linux::grep::output::line-number   # -n / --line-number — prefix each match with line number
topic::linux::grep::output::filename      # -H / --with-filename — always print filename (default with 2+ files)
topic::linux::grep::output::no-filename   # -h / --no-filename — suppress filename prefix
topic::linux::grep::output::only-matching # -o / --only-matching — print only the matched part, not the whole line
topic::linux::grep::output::files-with-match # -l / --files-with-matches — print only filenames that contain a match
topic::linux::grep::output::files-without-match # -L / --files-without-match — print filenames with no match
topic::linux::grep::output::null-separator # --null / -Z — separate filenames with NUL (safe for xargs -0)
topic::linux::grep::output::label         # --label=NAME — use NAME as filename for stdin matches (useful in scripts)
topic::linux::grep::output::color         # --color=auto/always/never — highlight matched text (GNU grep)
topic::linux::grep::output::byte-offset   # -b / --byte-offset — print byte offset of match before each line
topic::linux::grep::output::no-messages   # -s / --no-messages — suppress errors about missing or unreadable files (grep -rs over /etc); exit 2 still reported
```

---

### File and Directory Selection

```
topic::linux::grep::files::recursive      # -r / --recursive — recurse into subdirectories
topic::linux::grep::files::dereference    # -R / --dereference-recursive — recurse and follow symlinks
topic::linux::grep::files::include        # --include='*.java' — only search files matching glob
topic::linux::grep::files::exclude        # --exclude='*.log' — skip files matching glob
topic::linux::grep::files::exclude-dir    # --exclude-dir='.git' — skip directories matching name
topic::linux::grep::files::null-filename  # -Z with -l: NUL-terminate filenames for safe xargs -0 pipelines
topic::linux::grep::files::devices        # -D skip/read — how to handle devices, FIFOs, sockets
topic::linux::grep::files::binary         # -a / --text — treat binary files as text; -I skip binary files
topic::linux::grep::files::binary-match   # -U / --binary — do not strip CR on Windows; default on Unix is text mode
```

---

### Context Flags

```
topic::linux::grep::context::after        # -A N / --after-context=N — print N lines after each match
topic::linux::grep::context::before       # -B N / --before-context=N — print N lines before each match
topic::linux::grep::context::around       # -C N / --context=N — print N lines before and after (both)
topic::linux::grep::context::separator    # -- separator printed between non-contiguous context groups (default --)
topic::linux::grep::context::group-separator # --group-separator=SEP — customize the -- separator string
topic::linux::grep::context::no-group-separator # --no-group-separator — suppress the -- between groups entirely
```

---

### Performance and Large-Scale Search

```
topic::linux::grep::perf::fixed-strings   # -F is fastest — no regex engine; use when pattern is a literal string
topic::linux::grep::perf::mmap            # GNU grep uses mmap for large files — faster than read() on many systems
topic::linux::grep::perf::locale          # LC_ALL=C speeds up grep significantly — disables multibyte char handling
topic::linux::grep::perf::quiet-exit      # -q exits on first match — fastest way to test for existence in scripts
topic::linux::grep::perf::max-count       # -m 1 stops at first match per file — avoids scanning rest of file
topic::linux::grep::perf::exclude-dirs    # always exclude .git node_modules build with --exclude-dir
topic::linux::grep::perf::vs-ripgrep      # rg (ripgrep) is faster for recursive codebase search; grep wins for pipes
```

---

### Combining grep with Pipelines

```
topic::linux::grep::pipe::xargs           # grep -rl 'pat' . | xargs grep 'other' — chain searches across files
topic::linux::grep::pipe::xargs-null      # grep -rlZ 'pat' . | xargs -0 sed — NUL-safe pipeline for filenames with spaces
topic::linux::grep::pipe::and-logic       # grep 'a' file | grep 'b' — AND: lines matching both patterns (sequential)
topic::linux::grep::pipe::or-logic        # grep -e 'a' -e 'b' file — OR: lines matching either pattern
topic::linux::grep::pipe::not-logic       # grep -v 'exclude' file — NOT: remove unwanted lines from stream
topic::linux::grep::pipe::count-occurrences # grep -o 'pat' file | wc -l — count total occurrences, not just lines
topic::linux::grep::pipe::extract-field   # grep -o '[0-9]\+' file — extract all numbers; combine with sort | uniq -c
topic::linux::grep::pipe::process-substitution # grep 'pat' <(command) — grep output of a command without temp file
topic::linux::grep::pipe::parallel        # parallel grep 'pat' ::: file1 file2 file3 — GNU parallel for speed
topic::linux::grep::pipe::line-buffered   # --line-buffered — flush each line: tail -f app.log | grep --line-buffered ERROR | awk … shows matches live instead of in delayed buffered blocks
```

---

### Practical Patterns

Real-world grep one-liners worth encoding as cards. Each represents a reusable
pattern, not just a flag reference.

```
topic::linux::grep::pattern::ip-address   # grep -E '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b' — extract IPv4 addresses
topic::linux::grep::pattern::email        # grep -E '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' — email extract
topic::linux::grep::pattern::blank-lines  # grep -c '^$' file — count blank lines; grep -v '^$' — remove blank lines
topic::linux::grep::pattern::config-active-lines # grep -Ev '^[[:space:]]*(#|;|$)' file.conf — only the active settings: drops comments, indented comments, blank lines
topic::linux::grep::pattern::todo-comments # grep -rn 'TODO\|FIXME\|HACK' --include='*.java' . — find code annotations
topic::linux::grep::pattern::log-errors   # grep -i 'error\|exception\|fatal' app.log — broad error scan in logs
topic::linux::grep::pattern::between-patterns # grep -A 100 'START' file | grep -B 100 'END' — extract between markers
topic::linux::grep::pattern::unique-matches # grep -oh '\b\w\+\b' file | sort | uniq -c | sort -rn — word frequency
topic::linux::grep::pattern::diff-additions # grep '^+' file.diff | grep -v '^+++' — extract added lines from a diff
topic::linux::grep::pattern::process-find # ps aux | grep '[p]rocess' — bracket trick avoids grep matching itself
topic::linux::grep::pattern::recursive-replace # grep -rl 'old' . | xargs sed -i 's/old/new/g' — find-and-replace in tree
topic::linux::grep::pattern::line-range   # awk + grep: grep -n 'pat' file | cut -d: -f1 — get line numbers only
topic::linux::grep::pattern::multiline    # grep -Pzo 'start.*?end' — PCRE with -z for pseudo-multiline matching
```

---

## Text Processing

```
topic::linux::cut::fields                 # cut -d: -f1,3 /etc/passwd — delimiter + field list; ranges -f2-4; -f1- to end
topic::linux::cut::chars-bytes            # -c character positions, -b byte positions — fixed-width data; differ in multibyte locales
topic::linux::cut::flag                   # leaves: ::flag::only-delimited (-s skip lines without delimiter), ::flag::output-delimiter, ::flag::complement
topic::linux::cut::limits                 # single-char delimiter only, cannot reorder fields, no regex — reach for awk beyond these
topic::linux::paste::columns              # paste f1 f2 — join files line-by-line side by side; -d sets delimiters
topic::linux::paste::serial               # paste -s -d, file — turn a column into one delimited row (join lines)
topic::linux::column::table               # column -t — align whitespace-separated data into a table; -s ',' input separator
topic::linux::column::modern              # util-linux column: -N names, -J JSON output, -H hide columns — pretty-print /etc/fstab, mount output
topic::linux::tee::dual-write             # cmd | tee file — write to file AND pass through stdout; -a appends; watch and log at once
topic::linux::tee::sudo-pattern           # echo line | sudo tee -a /etc/conf >/dev/null — write root-owned files (redirection runs as YOUR user)
topic::linux::tee::fan-out                # tee >(cmd1) >(cmd2) >/dev/null — process substitution fan-out to multiple consumers
topic::linux::printf::format              # printf '%s\n' "$var" — %s %d %f %x %o %e; the safe, portable echo replacement
topic::linux::printf::width-pad           # %-10s left-align, %08d zero-pad, %6.2f precision — fixed-width reports from scripts
topic::linux::printf::escapes             # \n \t \0 \xHH in the FORMAT string only; %b interprets escapes in arguments
topic::linux::printf::quote               # %q — shell-quote output for safe re-use/eval; bash printf -v var assigns instead of printing
topic::linux::printf::vs-echo             # echo -e/-n vary across shells/OS; printf is POSIX-stable — use printf in scripts
topic::linux::sort::keys                  # sort -t: -k3,3n file — field separator + key start,end; repeatable -k for tie-breakers
topic::linux::sort::flag                  # leaves: ::flag::numeric (-n), ::flag::human (-h 2K/1G), ::flag::reverse (-r), ::flag::unique (-u), ::flag::version (-V), ::flag::random (-R), ::flag::check (-c)
topic::linux::sort::stability             # -s stable sort; default last-resort comparison can surprise; locale changes order — LC_ALL=C for bytewise
topic::linux::sort::big-files             # external merge sort: works beyond RAM; -S 2G buffer, -T tmpdir, --parallel; LC_ALL=C speeds up hugely
topic::linux::uniq::adjacent              # uniq collapses ADJACENT duplicates only — input must be sorted first (or use awk '!seen[$0]++')
topic::linux::uniq::flag                  # leaves: ::flag::count (-c), ::flag::duplicates (-d only repeated), ::flag::unique (-u only singletons), ::flag::skip-fields (-f N), ::flag::ignore-case (-i)
topic::linux::uniq::top-n                 # sort | uniq -c | sort -rn | head — the canonical frequency-count pipeline
topic::linux::comm::columns               # comm sorted1 sorted2 — col1 only-in-1, col2 only-in-2, col3 common; input MUST be sorted
topic::linux::comm::suppress              # -12 common only (intersection), -13 only-in-2, -23 only-in-1 — set operations on line sets
topic::linux::join::fields                # join -t, -1 2 -2 1 f1 f2 — merge two SORTED files on a shared key field, like a SQL inner join; -a1 keeps unpaired
topic::linux::diff::unified               # diff -u old new — unified format (what git shows); -r recursive dirs, -q brief (differ y/n)
topic::linux::diff::exit-codes            # 0 same, 1 differ, 2 trouble — scriptable comparison: diff -q a b >/dev/null
topic::linux::diff::patch-workflow        # diff -u orig new > fix.patch; patch -p1 < fix.patch — share and apply edits without VCS
topic::linux::diff::flag                  # leaves: ::flag::ignore-ws (-w/-b), ::flag::side-by-side (-y), ::flag::ignore-blank (-B), ::flag::new-file (-N)
topic::linux::delta::what                 # delta — syntax-highlighting pager for diff/git output; side-by-side, line numbers, navigate
topic::linux::delta::git-integration      # git config core.pager delta; interactive.diffFilter 'delta --color-only'; delta a b directly
topic::linux::shuf::usage                 # shuf file — shuffle lines; -n 5 random sample; -i 1-100 integer range; -e shuffle args
topic::linux::shuf::recipe                # random line: shuf -n1 file; sample big data before an expensive pipeline; -r with repetition
topic::linux::seq::args                   # seq LAST | seq FIRST LAST | seq FIRST STEP LAST — one arg starts at 1; the MIDDLE of three args is the increment
topic::linux::seq::format                 # -w zero-pad to equal width, -s SEP change separator (default newline), -f '%03g' printf-style float format
topic::linux::seq::vs-brace               # variable/computed bounds and steps (unlike literal {1..5}); {a..b} is faster but literal-only — prefer C-style for over parsing seq
```

---

## sed

The stream editor in full: execution model, addresses, the `s` command,
hold space, branching, multiline windows, in-place portability hazards,
GNU extensions, and one-liner patterns.

### Core Concepts and Execution Model

```
topic::linux::sed::concepts::what         # sed: stream editor; reads input line by line, applies script of commands, writes to stdout
topic::linux::sed::concepts::execution-cycle # execution cycle: read line → apply all commands → (auto-)print → next line
topic::linux::sed::concepts::pattern-space # pattern space: working buffer holding current line; commands read and modify it
topic::linux::sed::concepts::hold-space   # hold space: secondary persistent buffer; survives across lines; empty at start
topic::linux::sed::concepts::line-oriented # sed is line-oriented by default; each line processed independently unless multiline commands used
topic::linux::sed::concepts::non-destructive # non-destructive: input files unchanged unless -i used; output goes to stdout
topic::linux::sed::concepts::auto-print   # auto-print: pattern space printed at end of cycle unless -n suppresses it
topic::linux::sed::concepts::exit-codes   # exit codes: 0 = success, 1 = syntax error or no match (-n with s///), 2 = bad usage
topic::linux::sed::concepts::vs-awk       # sed vs awk: sed = line transform / substitution; awk = field extraction, math, arrays
topic::linux::sed::concepts::vs-grep      # sed vs grep: grep = filter lines by pattern; sed = transform lines (also can filter)
topic::linux::sed::concepts::vs-tr        # sed vs tr: tr = character-by-character translation; sed = regex-based substitution
```

---

### Program Structure and Invocation

```
topic::linux::sed::invoke::basic          # sed 'script' file: single-quoted script + file arg
topic::linux::sed::invoke::stdin          # echo "text" | sed 'script': read from stdin; most common pipeline usage
topic::linux::sed::invoke::multiple-e     # sed -e 'cmd1' -e 'cmd2': multiple -e flags; each is a script fragment
topic::linux::sed::invoke::script-file    # sed -f script.sed file: read commands from file; preferred for long scripts
topic::linux::sed::invoke::e-and-f        # -e and -f can be combined: sed -f base.sed -e 's/extra/fix/' file
topic::linux::sed::invoke::n-flag         # -n / --quiet / --silent: suppress auto-print; only explicit p commands produce output
topic::linux::sed::invoke::multiple-files # sed 'script' file1 file2: processes files sequentially; line numbers continue across files
topic::linux::sed::invoke::semicolons     # semicolons: separate commands on one line: sed 's/a/b/;s/c/d/' — not all commands support it
topic::linux::sed::invoke::braces         # braces: group commands under one address: /pat/{ cmd1; cmd2 }
topic::linux::sed::invoke::comments       # comments: # at start of line (POSIX); GNU sed allows # anywhere in script
topic::linux::sed::invoke::shebang        # shebang: #!/usr/bin/env sed -f — make .sed file executable (rare but valid)
```

---

### Addresses

Addresses select which lines a command applies to. A command without an address applies to every line.

```
topic::linux::sed::addr::none             # no address: command applies to every line in the pattern space
topic::linux::sed::addr::line-number      # N: apply to line number N only (1-indexed); N=0 used only with some GNU extensions
topic::linux::sed::addr::last-line        # $: apply to the last line of input; works with single or multiple files
topic::linux::sed::addr::regex            # /regex/: apply to lines matching the regex
topic::linux::sed::addr::regex-delim      # \cregexc: alternate regex delimiter: \|regex| — useful when regex contains /
topic::linux::sed::addr::first-step       # first~step (GNU): 0~2 every even line, 1~2 every odd, 2~3 every third starting at 2
topic::linux::sed::addr::range-line       # N,M: apply from line N to line M (inclusive)
topic::linux::sed::addr::range-regex      # /pat1/,/pat2/: apply from first match of pat1 to next match of pat2 (inclusive)
topic::linux::sed::addr::range-line-regex # N,/pat/: from line N to first line after N matching pat
topic::linux::sed::addr::range-regex-plus # /pat/,+N (GNU): from match of pat through the next N lines
topic::linux::sed::addr::range-regex-tilde # /pat/,~N (GNU): from match of pat to next multiple of N
topic::linux::sed::addr::negation         # addr!cmd: apply command to lines NOT matching the address
topic::linux::sed::addr::negation-range   # addr1,addr2!cmd: negate a range — apply to everything outside range
topic::linux::sed::addr::zero             # 0,/pat/: match pat even on first line (GNU); without 0, /pat/,/pat/ skips first line
```

---

### The Substitution Command — s

The most-used sed command; deserves deep coverage.

```
topic::linux::sed::sub::basic             # s/regex/replacement/: replace first match of regex with replacement on each line
topic::linux::sed::sub::global            # s/regex/replacement/g: replace ALL matches on the line (not just first)
topic::linux::sed::sub::nth               # s/regex/replacement/N: replace only the Nth match (GNU; N=2 replaces second match)
topic::linux::sed::sub::nth-global        # s/regex/replacement/Ng (GNU): replace Nth and all subsequent matches
topic::linux::sed::sub::ignore-case       # s/regex/replacement/I or /i (GNU): case-insensitive match
topic::linux::sed::sub::print             # s/regex/replacement/p: print line if substitution was made (use with -n for changed-only)
topic::linux::sed::sub::write             # s/regex/replacement/w file: write line to file if substitution was made
topic::linux::sed::sub::exec              # s/regex/replacement/e (GNU): execute replacement as shell command; output replaces line
topic::linux::sed::sub::multiline-flag    # s/regex/replacement/m (GNU): ^ and $ match start/end of each embedded newline
topic::linux::sed::sub::flags-combined    # combining flags: s/pat/rep/gI, s/pat/rep/2g, s/pat/rep/gp — order matters for some
topic::linux::sed::sub::delimiter         # alternate delimiter: s|/path/|/new/|g — any character after s is delimiter
topic::linux::sed::sub::ampersand         # & in replacement: refers to entire matched text; \& to insert literal &
topic::linux::sed::sub::backreference     # \1 … \9 in replacement: backreferences to capture groups \(…\) in BRE
topic::linux::sed::sub::backreference-ere # ERE backreferences (GNU -E): (…) groups; \1 in replacement still works
topic::linux::sed::sub::newline-in-repl   # \n in replacement: insert literal newline into output
topic::linux::sed::sub::escape-in-repl    # \u \l \U \L \E in replacement (GNU): uppercase/lowercase transforms on replacement text
topic::linux::sed::sub::empty-regex       # empty regex //: reuse the most recently compiled regex (POSIX; useful for chaining)
```

---

### Deletion, Printing, and Quit Commands

```
topic::linux::sed::cmd::d                 # d: delete pattern space; start next cycle without printing
topic::linux::sed::cmd::D                 # D: delete up to and including first newline in pattern space; restart cycle with remainder
topic::linux::sed::cmd::p                 # p: print pattern space; with auto-print on produces duplicate; use -n to control
topic::linux::sed::cmd::P                 # P: print up to and including first newline in pattern space (multiline complement to p)
topic::linux::sed::cmd::q                 # q [exit-code]: quit after printing current line; optional exit code (GNU)
topic::linux::sed::cmd::Q                 # Q [exit-code] (GNU): quit WITHOUT printing current line
topic::linux::sed::cmd::q-vs-Q            # q vs Q: q prints then quits; Q quits silently — Q like head -n without output
topic::linux::sed::cmd::n                 # n: print pattern space (if auto-print on), then read next line into pattern space
topic::linux::sed::cmd::N                 # N: append next line to pattern space (joins with \n); advances input without printing
topic::linux::sed::cmd::l                 # l: print pattern space in unambiguous form; non-printable chars shown as \n, \t, \\ etc.
topic::linux::sed::cmd::l-width           # l N (GNU): l with line-wrap width N; l 0 = no wrapping
topic::linux::sed::cmd::equals            # =: print current line number to stdout (before pattern space if auto-print on)
```

---

### Insert, Append, and Change Commands

```
topic::linux::sed::cmd::i                 # i\text or i text (GNU): insert text BEFORE current line (printed, pattern space unchanged)
topic::linux::sed::cmd::a                 # a\text or a text (GNU): append text AFTER current line (printed after pattern space)
topic::linux::sed::cmd::c                 # c\text: replace (change) entire selected lines with text; for ranges, text printed once at end
topic::linux::sed::cmd::i-a-multiline     # multiline i/a/c: end each line with \\\n in POSIX; GNU allows \n in text directly
topic::linux::sed::cmd::i-a-with-address  # a and i with line address: sed '3a\new line' — insert/append at specific line
topic::linux::sed::cmd::c-range           # c with range address: replaces entire range with one text block (not line by line)
```

---

### Read and Write Commands

```
topic::linux::sed::cmd::r                 # r file: read file and append its contents after current line (file not found = silent)
topic::linux::sed::cmd::R                 # R file (GNU): read one line from file and append after current line
topic::linux::sed::cmd::w                 # w file: write pattern space to file (truncates at first w, appends thereafter)
topic::linux::sed::cmd::W                 # W file (GNU): write first line of pattern space (up to \n) to file
topic::linux::sed::cmd::r-template        # r + address: insert file contents after matching line — template injection pattern
```

---

### Hold Space and Pattern Space

The hold space is sed's mechanism for multi-line and state-preserving operations.

```
topic::linux::sed::hold::h                # h: copy pattern space to hold space (overwrites hold space)
topic::linux::sed::hold::H                # H: append pattern space to hold space (with \n separator)
topic::linux::sed::hold::g                # g: copy hold space to pattern space (overwrites pattern space)
topic::linux::sed::hold::G                # G: append hold space to pattern space (with \n separator)
topic::linux::sed::hold::x                # x: exchange pattern space and hold space
topic::linux::sed::hold::initial-state    # hold space initial state: empty string (not newline) at program start
topic::linux::sed::hold::h-H-difference   # h vs H: h replaces; H appends with \n — H accumulates, h resets
topic::linux::sed::hold::g-G-difference   # g vs G: g replaces pattern space; G appends hold to pattern — G adds, g replaces
topic::linux::sed::hold::x-swap           # x swap pattern: classic use — save current line in hold while processing stored line
topic::linux::sed::hold::reverse-lines    # reverse file lines: sed -n '1!G;h;$p' — accumulate in hold, print at EOF
topic::linux::sed::hold::join-lines       # join lines with hold space: H to accumulate, G to retrieve for output
```

---

### Branching and Labels

```
topic::linux::sed::branch::label          # :label — define a branch target label (max 7 chars in POSIX; GNU unlimited)
topic::linux::sed::branch::b              # b label: unconditional branch to label; bare b branches to end of script (skip remaining commands)
topic::linux::sed::branch::t              # t label: branch to label only if a substitution was made since last t or input line
topic::linux::sed::branch::T              # T label (GNU): branch to label only if NO substitution was made since last t/T or input line
topic::linux::sed::branch::t-reset        # t flag resets: after t or T fires, the substitution flag is cleared; also reset at start of each cycle
topic::linux::sed::branch::loop-idiom     # loop with b: :top; s/pat/rep/; /pat/b top — keep substituting until no more matches
topic::linux::sed::branch::t-loop         # t loop: :top; s/two spaces/one space/; t top — converge multi-space to single space
topic::linux::sed::branch::skip-idiom     # skip with b: /pat/b end; (commands); :end — skip commands for matching lines
topic::linux::sed::branch::b-end          # bare b (no label): skip all remaining commands for this cycle; next iteration
```

---

### Transliteration — y command

```
topic::linux::sed::y::basic               # y/source/dest/: transliterate each character in source to corresponding char in dest
topic::linux::sed::y::length-match        # source and dest must have equal length; sed exits with error if mismatched
topic::linux::sed::y::delimiter           # alternate delimiter: y|abc|ABC| — same rule as s command
topic::linux::sed::y::escape-sequences    # \n in y: matches/produces newline; \\ for literal backslash
topic::linux::sed::y::vs-tr               # y vs tr: y is sed-internal per-line, regex-addressed; tr is a separate command, whole stream
topic::linux::sed::y::uppercase           # y/abcdefghijklmnopqrstuvwxyz/ABCDEFGHIJKLMNOPQRSTUVWXYZ/: uppercase all alpha (portable)
```

---

### Multiline Commands

sed's built-in multiline support via N, P, D and the hold space.

```
topic::linux::sed::multiline::N           # N: append next line to pattern space joined by \n; enables matching across line boundaries
topic::linux::sed::multiline::P           # P: print up to first \n in pattern space; complement to N for output control
topic::linux::sed::multiline::D           # D: delete up to first \n; restart script with remainder — slides window forward
topic::linux::sed::multiline::NPD-trio    # N/P/D trio: together implement a sliding window over multiple lines
topic::linux::sed::multiline::join-next   # join next line: N; s/\n/ /: replace newline with space — join continuation lines
topic::linux::sed::multiline::match-across # match across lines: N; s/pattern\nacontinuation/replacement/: two-line pattern match
topic::linux::sed::multiline::paragraph-mode # paragraph accumulation: H every line, print on blank line or EOF — process block at once
topic::linux::sed::multiline::rs-gnu      # GNU sed -z: NUL-separated records instead of newline; enables true multiline with \n in regex
topic::linux::sed::multiline::z-flag      # -z / --null-data (GNU): read NUL-terminated records; process whole files as one record with -z
```

---

### In-Place Editing

The most commonly needed sed operation with the most portability hazards.

```
topic::linux::sed::inplace::what          # in-place: modify file contents directly instead of writing to stdout
topic::linux::sed::inplace::gnu-i         # GNU sed: sed -i 's/old/new/g' file — no backup; modifies file in place
topic::linux::sed::inplace::gnu-i-backup  # GNU backup: sed -i.bak 's/old/new/g' file — creates file.bak before modifying
topic::linux::sed::inplace::bsd-i         # BSD/macOS sed: -i '' required for no backup: sed -i '' 's/old/new/g' file
topic::linux::sed::inplace::bsd-backup    # BSD backup: sed -i.bak 's/old/new/g' file — same syntax but space is part of flag
topic::linux::sed::inplace::gnu-vs-bsd    # GNU vs BSD -i: GNU -i.bak (no space); BSD -i .bak (with space) OR -i.bak also works on BSD
topic::linux::sed::inplace::portable      # portable in-place: sed 's/old/new/' file > tmp && mv tmp file — always works
topic::linux::sed::inplace::portable-backup # portable backup: cp file file.bak; sed -i 's/old/new/' file (GNU) or equivalent
topic::linux::sed::inplace::multiple-files # in-place multiple files: sed -i 's/pat/rep/g' *.conf — applies to each file independently
topic::linux::sed::inplace::xargs         # find + xargs: find . -name '*.java' | xargs sed -i 's/old/new/g' — bulk in-place
topic::linux::sed::inplace::symlinks      # symlinks with -i: GNU dereferences and replaces file; BSD may break symlink
topic::linux::sed::inplace::atomic        # GNU -i atomicity: sed writes to temp file then renames — atomic on same filesystem
```

---

### Regex in sed

```
topic::linux::sed::regex::bre-default     # BRE (basic): default regex in sed; grouping is \(…\), alternation is \|, quantifiers \{n,m\}
topic::linux::sed::regex::ere-flag        # ERE (extended): -E or --regexp-extended (GNU); -E on BSD; grouping (…), |, {n,m}
topic::linux::sed::regex::dot             # .: matches any single character except newline (unless -z with embedded \n)
topic::linux::sed::regex::star            # *: zero or more of preceding; greedy
topic::linux::sed::regex::anchors         # ^: start of pattern space; $: end of pattern space (before \n in multiline)
topic::linux::sed::regex::char-class      # [abc], [a-z], [^abc]: character class, range, negation
topic::linux::sed::regex::posix-classes   # [:alpha:], [:digit:], [:space:], [:upper:], [:lower:], etc. — POSIX bracket expressions
topic::linux::sed::regex::bre-group       # BRE grouping: \(…\) — backslash required; back-reference \1 in regex and replacement
topic::linux::sed::regex::ere-group       # ERE grouping: (…) — no backslash; \1 backreference still uses backslash
topic::linux::sed::regex::alternation-bre # BRE alternation: \| (GNU extension); not POSIX BRE standard
topic::linux::sed::regex::alternation-ere # ERE alternation: | — standard in ERE; sed -E 'pat1|pat2'
topic::linux::sed::regex::quantifier-bre  # BRE quantifiers: \{n\} exact, \{n,\} at least, \{n,m\} range; \? \+ also GNU
topic::linux::sed::regex::quantifier-ere  # ERE quantifiers: {n}, {n,}, {n,m}, ?, + — no backslash required
topic::linux::sed::regex::newline         # \n in regex: matches embedded newline in pattern space (after N command)
topic::linux::sed::regex::word-boundary   # \b \w \W (GNU): word boundary and word-character shortcuts; not POSIX
topic::linux::sed::regex::greedy          # sed regex is always greedy; no lazy quantifier in POSIX or GNU sed
topic::linux::sed::regex::empty-reuse     # empty regex //: reuses last compiled regex — shared across s, /addr/, etc.
```

---

### GNU sed Extensions

```
topic::linux::sed::gnu::e-flag            # sed -E / --regexp-extended: enable ERE (available in GNU and BSD sed)
topic::linux::sed::gnu::z-flag            # sed -z / --null-data: NUL-delimited records; process files with embedded newlines
topic::linux::sed::gnu::s-exec            # s///e flag: execute replacement as shell command; stdout replaces pattern space
topic::linux::sed::gnu::s-case            # s///I or s///i: case-insensitive substitution (not POSIX)
topic::linux::sed::gnu::R-command         # R file: read one line from file into stream (not the whole file like r)
topic::linux::sed::gnu::W-command         # W file: write first line of pattern space to file
topic::linux::sed::gnu::Q-command         # Q [code]: quit without printing current line; exit with optional code
topic::linux::sed::gnu::T-command         # T label: branch if no substitution since last line/t/T — complement of t
topic::linux::sed::gnu::addr-step         # first~step address: 0~2 even lines, 1~2 odd lines, 1~3 every third from 1
topic::linux::sed::gnu::addr-plus         # addr,+N: match addr through N more lines; /pat/,+2 matches pat plus 2 following lines
topic::linux::sed::gnu::addr-tilde        # addr,~N: match addr through next line whose number is a multiple of N
topic::linux::sed::gnu::addr-zero         # 0,/pat/: allows /pat/ to match line 1; standard /pat/,/pat/ would miss line 1
topic::linux::sed::gnu::case-transforms   # \u \l \U \L \E in s replacement: upper/lowercase transforms on replacement text
topic::linux::sed::gnu::l-width           # l N: wrap l output at column N; l 0 = no wrap
topic::linux::sed::gnu::multiline-iac     # i/a/c accept \n directly: GNU allows newlines inside text without trailing backslash
topic::linux::sed::gnu::sandbox           # --sandbox (GNU 4.3+): disallow r, w, e commands — safe mode for untrusted scripts
topic::linux::sed::gnu::debug             # --debug (GNU 4.6+): trace execution showing pattern space after each command
topic::linux::sed::gnu::posix             # --posix (GNU): disable GNU extensions; strict POSIX mode for portability testing
```

---

### Portability and Variants

```
topic::linux::sed::portability::posix     # POSIX sed: baseline; all POSIX-conforming seds share core commands s d p q n N P D h H g G x y = r w b t : l
topic::linux::sed::portability::bsd-sed   # BSD sed (macOS default /usr/bin/sed): mostly POSIX; -i needs '' for no backup; no -z, no T, no step addresses
topic::linux::sed::portability::gnu-sed   # GNU sed (Linux default, gsed on macOS via Homebrew): superset of POSIX; all extensions
topic::linux::sed::portability::macos-gsed # macOS gsed: brew install gnu-sed; gsed has GNU extensions; /usr/bin/sed is BSD
topic::linux::sed::portability::busybox-sed # BusyBox sed: reduced GNU subset; common in containers; -i works; some GNU extensions absent
topic::linux::sed::portability::i-hazard  # -i portability hazard: GNU = -i.bak (no space); BSD = -i .bak (space) or -i '' for no backup
topic::linux::sed::portability::ERE-flag  # -E flag: supported by both GNU and BSD sed (GNU also accepts --regexp-extended)
topic::linux::sed::portability::avoid-gnu # avoid for portability: -z, T, R, W, Q, first~step, addr,+N, s///e, case transforms, --debug
topic::linux::sed::portability::label-length # label length: POSIX allows only 8 chars; GNU unlimited; keep labels short for portability
topic::linux::sed::portability::semicolon # semicolon after d/q/b/t: some POSIX seds reject commands after d on same line; use -e instead
topic::linux::sed::portability::c-newline # c/i/a trailing backslash: POSIX requires text on next line after \; GNU allows text on same line
```

---

### Practical Patterns

Real-world sed one-liners and idioms worth encoding as cards.

```
topic::linux::sed::pattern::substitute-basic # basic substitution: sed 's/foo/bar/' file — replace first foo per line
topic::linux::sed::pattern::substitute-global # global substitution: sed 's/foo/bar/g' file — replace all foo per line
topic::linux::sed::pattern::substitute-nth # nth occurrence: sed 's/foo/bar/2' file — replace second foo per line (GNU)
topic::linux::sed::pattern::case-insensitive # case-insensitive sub: sed 's/foo/bar/I' file (GNU) — matches Foo, FOO, etc.
topic::linux::sed::pattern::delete-lines  # delete matching lines: sed '/pattern/d' file — equivalent of grep -v
topic::linux::sed::pattern::print-matching # print only matching: sed -n '/pattern/p' file — equivalent of grep
topic::linux::sed::pattern::print-range   # print line range: sed -n '5,10p' file — lines 5–10 (like awk NR>=5&&NR<=10)
topic::linux::sed::pattern::delete-blank  # delete blank lines: sed '/^$/d' file — remove empty lines
topic::linux::sed::pattern::delete-comments # delete comment lines: sed '/^[[:space:]]*#/d' file — strip shell/config comments
topic::linux::sed::pattern::strip-trailing # strip trailing whitespace: sed 's/[[:space:]]*$//' file — clean line endings
topic::linux::sed::pattern::strip-leading # strip leading whitespace: sed 's/^[[:space:]]*//' file
topic::linux::sed::pattern::strip-both    # strip both: sed 's/^[[:space:]]*//;s/[[:space:]]*$//' file
topic::linux::sed::pattern::first-n       # print first N lines: sed 'Nq' file — faster than head for large files in some seds; q after line N
topic::linux::sed::pattern::last-n        # last N lines with hold: sed -n '$p' for last line; multi-line needs hold-space accumulation
topic::linux::sed::pattern::between-patterns # print between patterns: sed -n '/START/,/END/p' file — inclusive range
topic::linux::sed::pattern::between-exclusive # between exclusive: sed -n '/START/,/END/{/START/!{/END/!p}}' — body only
topic::linux::sed::pattern::add-prefix    # add prefix to lines: sed 's/^/PREFIX: /' file — prepend string to every line
topic::linux::sed::pattern::add-suffix    # add suffix to lines: sed 's/$/ SUFFIX/' file — append string to every line
topic::linux::sed::pattern::number-lines  # number lines: sed '=' file | sed 'N;s/\n/\t/' — print line number then line
topic::linux::sed::pattern::insert-after  # insert line after match: sed '/pattern/a\new line' file
topic::linux::sed::pattern::insert-before # insert line before match: sed '/pattern/i\new line' file
topic::linux::sed::pattern::replace-line  # replace entire matching line: sed '/pattern/c\replacement line' file
topic::linux::sed::pattern::extract-capture # extract captured group: sed -n 's/.*\(group\).*/\1/p' file — print only the capture
topic::linux::sed::pattern::multiline-join # join continuation lines: sed ':a;N;s/\\\n//;ba' file — join lines ending with backslash
topic::linux::sed::pattern::double-space  # double-space file: sed 'G' file — appends hold space (empty) after each line
topic::linux::sed::pattern::remove-html   # strip HTML tags: sed 's/<[^>]*>//g' file — remove all tags (simple cases only)
topic::linux::sed::pattern::csv-field     # extract CSV field: sed 's/^\([^,]*\),\([^,]*\),.*/\2/' — second comma-delimited field
topic::linux::sed::pattern::path-basename # extract basename: sed 's|.*/||' — remove everything up to last slash
topic::linux::sed::pattern::path-dirname  # extract dirname: sed 's|/[^/]*$||' — remove last slash component
topic::linux::sed::pattern::inplace-bulk  # bulk in-place: find . -name '*.conf' | xargs sed -i 's/old/new/g' — fleet edit
topic::linux::sed::pattern::dry-run       # dry-run in-place: sed 's/pat/rep/g' file (no -i) — preview changes before committing
topic::linux::sed::pattern::multiline-delete # delete multi-line block: sed '/START/,/END/d' file — remove block including markers
topic::linux::sed::pattern::reverse-lines # reverse line order: sed -n '1!G;h;$p' — classic hold-space accumulation
topic::linux::sed::pattern::exec-in-sub   # execute per-line: sed 's/.*/echo "&"/e' file (GNU -e flag) — run each line as command
```

---

## awk

The awk language in full: pattern–action rules, fields and records,
built-in variables and functions, arrays, getline, I/O redirection,
gawk extensions, portability, and one-liner patterns.

### Core Concepts and Execution Model

```
topic::linux::awk::concepts::what         # awk: pattern-scanning and text-processing language; reads records, applies pattern–action rules
topic::linux::awk::concepts::execution-model # execution model: for each record, test every rule's pattern; if match, run action
topic::linux::awk::concepts::record       # record: one unit of input; default = one line (terminated by RS)
topic::linux::awk::concepts::field        # field: subdivision of a record; default split on whitespace; accessed as $1, $2…
topic::linux::awk::concepts::pattern-action # pattern–action pair: /regex/ { action } — foundation of every awk program
topic::linux::awk::concepts::implicit-print # implicit print: pattern with no action prints the whole record ($0)
topic::linux::awk::concepts::pipeline-tool # awk as pipeline citizen: reads stdin, writes stdout; composes with grep, sort, curl
topic::linux::awk::concepts::vs-sed       # awk vs sed: sed = stream editor (line substitutions); awk = programmable (fields, math, arrays)
topic::linux::awk::concepts::vs-python    # awk vs python: awk wins for quick field-based transforms in pipelines; python wins for complex logic
topic::linux::awk::concepts::vs-cut       # awk vs cut: cut splits on fixed delimiter only; awk splits on regex, computes, reorders
```

---

### Program Structure

```
topic::linux::awk::structure::inline      # inline program: awk 'program' file — single-quoted to protect from shell
topic::linux::awk::structure::program-file # program file: awk -f script.awk file — read program from file; preferred for long programs
topic::linux::awk::structure::multiple-rules # multiple rules: awk 'pat1{act1} pat2{act2}' — each tested against every record
topic::linux::awk::structure::begin       # BEGIN { }: runs once before any input is read; initialize variables, print headers
topic::linux::awk::structure::end         # END { }: runs once after all input is consumed; print summaries, totals, reports
topic::linux::awk::structure::begin-end-only # BEGIN/END without input: awk 'BEGIN{print "hello"}' — no file needed
topic::linux::awk::structure::multiple-begin # multiple BEGIN blocks: executed in order; legal in gawk, portable in POSIX
topic::linux::awk::structure::multiple-end # multiple END blocks: executed in order; NR/FNR still reflect last processed record
topic::linux::awk::structure::comments    # comments: # to end of line — only outside string literals
topic::linux::awk::structure::semicolon   # semicolons: separate statements on same line: { x=1; y=2; print x+y }
topic::linux::awk::structure::backslash-newline # line continuation: backslash at end of line continues onto next — for readability
```

---

### Patterns

```
topic::linux::awk::pattern::regex         # /regex/: match records where $0 matches the regular expression
topic::linux::awk::pattern::negated-regex # !/regex/: match records where $0 does NOT match
topic::linux::awk::pattern::field-regex   # $2 ~ /regex/: match on a specific field; $2 !~ /regex/ for negation
topic::linux::awk::pattern::expression    # expression pattern: NR > 5, $3 == "ERROR" — any boolean expression
topic::linux::awk::pattern::range         # range pattern: /start/,/end/ — matches from first occurrence of start to end (inclusive)
topic::linux::awk::pattern::range-expression # range with expressions: NR==5,NR==10 — match records 5 through 10
topic::linux::awk::pattern::begin         # BEGIN: special pattern; runs before input; not a record-level test
topic::linux::awk::pattern::end           # END: special pattern; runs after all input; NR holds total record count
topic::linux::awk::pattern::beginfile     # BEGINFILE: runs at start of each file (gawk only)
topic::linux::awk::pattern::endfile       # ENDFILE: runs at end of each file (gawk only)
topic::linux::awk::pattern::compound      # compound pattern: pat1 && pat2, pat1 || pat2, !pat — boolean combinators
topic::linux::awk::pattern::empty-action  # pattern with empty action: /ERROR/ { } — suppress matching lines (filter out)
```

---

### Fields and Records

```
topic::linux::awk::fields::dollar-n       # $1, $2 … $NF: positional field access; $0 = entire record
topic::linux::awk::fields::nf             # NF: number of fields in current record; $NF = last field
topic::linux::awk::fields::dollar-zero    # $0: the entire current record including original whitespace between fields
topic::linux::awk::fields::assignment     # field assignment: $2 = "new" — modifies field and rebuilds $0 with OFS
topic::linux::awk::fields::add-field      # extending fields: $(NF+1) = "extra" — appends a new field, updates NF
topic::linux::awk::fields::fs-default     # FS default: any run of whitespace (spaces and tabs); leading/trailing ignored
topic::linux::awk::fields::fs-single-space # FS=" " (default) vs FS=" ": single space = whitespace run; literal space = single char
topic::linux::awk::fields::fs-delimiter   # FS=",": split on literal comma — CSV-like processing
topic::linux::awk::fields::fs-regex       # FS="[,;:]": split on regex — multiple delimiter characters
topic::linux::awk::fields::fs-flag        # -F delimiter: set FS from command line: awk -F: '{print $1}' /etc/passwd
topic::linux::awk::fields::fs-tab         # -F'\t': tab delimiter — TSV files; or FS="\t" in BEGIN
topic::linux::awk::fields::fs-multi-char  # FS="||": multi-char literal delimiter (POSIX treats as regex)
topic::linux::awk::fields::ofs            # OFS: output field separator; inserted between fields when $0 is rebuilt or print uses comma
topic::linux::awk::fields::ofs-rebuild    # OFS rebuild trigger: assigning to any $n causes $0 to be rebuilt with OFS
topic::linux::awk::fields::rs             # RS: input record separator; default "\n" (newline)
topic::linux::awk::fields::rs-multiline   # RS="": paragraph mode — blank lines separate records; FS still splits fields
topic::linux::awk::fields::rs-regex       # RS as regex (gawk only): RS="[,\n]" — split records on multiple separators
topic::linux::awk::fields::ors            # ORS: output record separator; appended after each print; default "\n"
topic::linux::awk::fields::ors-custom     # ORS=",": join lines with comma; ORS="" for no separator between records
```

---

### Built-in Variables

```
topic::linux::awk::builtins::NR           # NR: total number of records read so far across all input files
topic::linux::awk::builtins::FNR          # FNR: record number within the current file (resets to 1 at each new file)
topic::linux::awk::builtins::NF           # NF: number of fields in the current record
topic::linux::awk::builtins::FS           # FS: input field separator (default: whitespace run)
topic::linux::awk::builtins::OFS          # OFS: output field separator (default: space)
topic::linux::awk::builtins::RS           # RS: input record separator (default: newline)
topic::linux::awk::builtins::ORS          # ORS: output record separator (default: newline)
topic::linux::awk::builtins::FILENAME     # FILENAME: name of the current input file; empty string when reading stdin
topic::linux::awk::builtins::ARGC-ARGV    # ARGC, ARGV: argument count and array; ARGV[0]="awk", ARGV[1]=first arg
topic::linux::awk::builtins::ENVIRON      # ENVIRON: associative array of environment variables; ENVIRON["HOME"]
topic::linux::awk::builtins::SUBSEP       # SUBSEP: separator for multi-dimensional array subscripts (default \034)
topic::linux::awk::builtins::OFMT         # OFMT: format for printing non-integer numbers with print (default "%.6g")
topic::linux::awk::builtins::CONVFMT      # CONVFMT: format for converting numbers to strings internally (default "%.6g")
topic::linux::awk::builtins::RT           # RT: text that matched RS (gawk only); useful when RS is a regex
```

---

### Operators

```
topic::linux::awk::operators::arithmetic  # arithmetic: + - * / % ^ (exponentiation); integer and float
topic::linux::awk::operators::string-concat # string concatenation: juxtaposition — a " " b joins without operator
topic::linux::awk::operators::assignment  # assignment: = += -= *= /= %= ^=
topic::linux::awk::operators::comparison  # comparison: == != < <= > >= — works for strings and numbers
topic::linux::awk::operators::string-vs-numeric # type coercion: variables are strings or numbers by context; "5" > "12" (string) but 5 < 12 (numeric)
topic::linux::awk::operators::regex-match # ~ and !~: regex match operators; $0 ~ /pat/ returns 1 if match
topic::linux::awk::operators::logical     # logical: && (AND), || (OR), ! (NOT)
topic::linux::awk::operators::ternary     # ternary: condition ? val_true : val_false
topic::linux::awk::operators::increment   # ++ and --: prefix and postfix increment/decrement
topic::linux::awk::operators::in          # in operator: key in array — tests existence without creating element
topic::linux::awk::operators::pipe-print  # print | "cmd": pipe print output to a shell command
topic::linux::awk::operators::getline-pipe # "cmd" | getline var: pipe command output into getline
```

---

### Control Flow

```
topic::linux::awk::control::if            # if (condition) { } else if { } else { } — standard conditional
topic::linux::awk::control::while         # while (condition) { } — pre-test loop
topic::linux::awk::control::do-while      # do { } while (condition) — post-test loop; body runs at least once
topic::linux::awk::control::for-c         # for (init; cond; incr) { } — C-style for loop
topic::linux::awk::control::for-in        # for (key in array) { } — iterate over array keys; order undefined
topic::linux::awk::control::break         # break: exit current while/for/do-while loop immediately
topic::linux::awk::control::continue      # continue: skip rest of loop body, go to next iteration
topic::linux::awk::control::next          # next: stop processing current record; move to next input record
topic::linux::awk::control::nextfile      # nextfile: stop processing current file; move to next input file (gawk/POSIX 2018)
topic::linux::awk::control::exit          # exit [status]: stop processing all input; jump to END block; set exit status
topic::linux::awk::control::exit-in-end   # exit in END: calling exit inside END block is a no-op (avoids infinite loop)
topic::linux::awk::control::delete        # delete array[key]: remove an element; delete array: remove all elements
```

---

### Built-in String Functions

```
topic::linux::awk::string::length         # length(str): number of characters in string; length (no arg) = length($0)
topic::linux::awk::string::substr         # substr(str, start [, len]): substring; 1-indexed; omit len = to end
topic::linux::awk::string::index          # index(str, substr): position of first occurrence; 0 if not found
topic::linux::awk::string::split          # split(str, arr [, fs]): split str into array arr on fs; returns field count
topic::linux::awk::string::split-regex    # split with regex fs: split("a1b2c", arr, /[0-9]/) → arr[1]="a", arr[2]="b"…
topic::linux::awk::string::sub            # sub(regex, replacement, [target]): replace first match in target (default $0)
topic::linux::awk::string::gsub           # gsub(regex, replacement, [target]): replace ALL matches; returns count of replacements
topic::linux::awk::string::sub-ampersand  # & in replacement: refers to matched text; "\\&" to insert literal &
topic::linux::awk::string::match          # match(str, regex): sets RSTART and RLENGTH; returns RSTART (0 if no match)
topic::linux::awk::string::rstart-rlength # RSTART: start of match from match(); RLENGTH: length (-1 if no match)
topic::linux::awk::string::match-array    # match(str, regex, arr): capture groups into arr (gawk only)
topic::linux::awk::string::sprintf        # sprintf(fmt, args…): format string like printf but return instead of print
topic::linux::awk::string::tolower        # tolower(str): convert all characters to lowercase
topic::linux::awk::string::toupper        # toupper(str): convert all characters to uppercase
topic::linux::awk::string::gensub         # gensub(regex, repl, how [, target]): like sub/gsub but returns new string; captures \1 (gawk only)
topic::linux::awk::string::patsplit       # patsplit(str, arr, regex [, seps]): split on matched fields not separators (gawk only)
topic::linux::awk::string::asort          # asort(arr [, dest]): sort array values; returns count (gawk only)
topic::linux::awk::string::asorti         # asorti(arr [, dest]): sort array keys; returns count (gawk only)
```

---

### Built-in Arithmetic Functions

```
topic::linux::awk::math::sin-cos          # sin(x), cos(x): trigonometric functions; argument in radians
topic::linux::awk::math::atan2            # atan2(y, x): arctangent of y/x; handles all quadrants
topic::linux::awk::math::exp-log          # exp(x): e^x; log(x): natural logarithm
topic::linux::awk::math::sqrt             # sqrt(x): square root
topic::linux::awk::math::int              # int(x): truncate toward zero (not floor); int(-2.9) = -2
topic::linux::awk::math::rand             # rand(): pseudo-random float in [0, 1); same sequence each run without srand
topic::linux::awk::math::srand            # srand([seed]): seed random number generator; srand() uses current time
```

---

### Arrays

```
topic::linux::awk::arrays::what           # awk arrays: associative (hash map); any string or number as key; no declaration needed
topic::linux::awk::arrays::create         # array[key] = value: create or overwrite element; element created on first access
topic::linux::awk::arrays::access         # array[key]: read element; returns "" (empty string) if key absent — no error
topic::linux::awk::arrays::in-test        # if (key in array): test existence without creating element (unlike array[key])
topic::linux::awk::arrays::delete         # delete array[key]: remove element; delete array: clear entire array
topic::linux::awk::arrays::for-in         # for (key in array): iterate over all keys; order is not guaranteed
topic::linux::awk::arrays::numeric-keys   # numeric keys: array[1], array[2] — still stored as string keys "1", "2"
topic::linux::awk::arrays::counting       # counting pattern: count[$1]++ — frequency map over a field
topic::linux::awk::arrays::accumulate     # accumulating: sum[$1] += $2 — running total per group key
topic::linux::awk::arrays::dedup          # deduplication: seen[$0]++ { next } — skip already-seen records
topic::linux::awk::arrays::multi-dim      # multi-dimensional: arr[i,j] — stored as arr[i SUBSEP j]; i in arr check uses same form
topic::linux::awk::arrays::multi-dim-test # multi-dim test: if ((i,j) in arr) — parentheses required
topic::linux::awk::arrays::split-into     # split(str, arr): populates arr[1]…arr[n]; previous contents replaced
topic::linux::awk::arrays::passing-to-func # arrays passed by reference to user-defined functions — modifications visible in caller
```

---

### User-Defined Functions

```
topic::linux::awk::functions::define      # function name(params) { body; return val } — define before or after use
topic::linux::awk::functions::call        # result = name(arg1, arg2): call with positional args; return value optional
topic::linux::awk::functions::return      # return expr: return a value; bare return exits with "" / 0
topic::linux::awk::functions::local-vars  # local variables: extra parameters in signature — convention: gap before them
topic::linux::awk::functions::local-convention # awk 'function f(x,    local1, local2) {}' — spaces signal intent to reader
topic::linux::awk::functions::global-scope # all variables are global by default; local vars via parameter list only
topic::linux::awk::functions::recursion   # recursion is supported; awk has no explicit stack limit in most implementations
topic::linux::awk::functions::array-param # array parameter: passed by reference; scalar parameters passed by value
```

---

### Input — getline

```
topic::linux::awk::getline::what          # getline: read next record from input manually; returns 1 (ok), 0 (EOF), -1 (error)
topic::linux::awk::getline::plain         # getline: reads next line of current input into $0; updates NR, FNR, NF
topic::linux::awk::getline::var           # getline var: reads next line into var; does NOT update $0 or NF
topic::linux::awk::getline::file          # getline < "file": read next line from a named file into $0
topic::linux::awk::getline::file-var      # getline var < "file": read next line from file into var; $0 unchanged
topic::linux::awk::getline::command       # "cmd" | getline: read one line from command output into $0
topic::linux::awk::getline::command-var   # "cmd" | getline var: read one line from command into var; $0 unchanged
topic::linux::awk::getline::loop          # while (("cmd" | getline line) > 0) — read all lines from command
topic::linux::awk::getline::close-reread  # close("cmd"): close pipe so next getline restarts the command
topic::linux::awk::getline::coprocess     # gawk coprocess: "cmd" |& getline — bidirectional pipe (gawk only)
topic::linux::awk::getline::risks         # getline risks: updates NR/FNR unexpectedly; prefer piping to awk over getline
```

---

### Output and I/O Redirection

```
topic::linux::awk::output::print          # print: print $0 (no args) or comma-separated list; appends ORS
topic::linux::awk::output::print-fields   # print $1, $3: print specific fields separated by OFS
topic::linux::awk::output::print-concat   # print $1 $3: concatenate without separator (no comma = string concat)
topic::linux::awk::output::printf         # printf "fmt", args: formatted output; does NOT append ORS automatically
topic::linux::awk::output::printf-formats # printf formats: %s string, %d integer, %f float, %e scientific, %g auto, %x hex
topic::linux::awk::output::printf-width   # printf "%-10s %5d\n": left-align with -, width, zero-pad with 0 prefix
topic::linux::awk::output::redirect-overwrite # print > "file": redirect to file; file opened once, appended for all subsequent prints
topic::linux::awk::output::redirect-append # print >> "file": append to existing file
topic::linux::awk::output::redirect-pipe  # print | "cmd": pipe output to shell command; same command kept open for session
topic::linux::awk::output::close          # close("file") / close("cmd"): flush and close; allows reopen or reuse
topic::linux::awk::output::stderr         # print "msg" > "/dev/stderr": write error messages to stderr
topic::linux::awk::output::dev-stdin      # getline < "/dev/stdin": explicitly read from stdin (gawk extension, some systems)
topic::linux::awk::output::fflush         # fflush(): flush stdout buffer; fflush("file") for specific stream — important in pipes
```

---

### Multiple Files and Arguments

```
topic::linux::awk::multifile::fnr-vs-nr   # FNR vs NR: FNR resets per file; NR counts total across all files
topic::linux::awk::multifile::filename    # FILENAME: name of current input file; "" for stdin
topic::linux::awk::multifile::first-file  # FNR==1: detect first record of a new file — print headers, reset state
topic::linux::awk::multifile::two-file-join # two-file join: NR==FNR { store[$1]=$0; next } { look up store[$1] } — classic pattern
topic::linux::awk::multifile::argv        # ARGV: array of arguments; manipulate to add/remove files dynamically
topic::linux::awk::multifile::var-assignment # var=value between files: awk -F, 'prog' file1 FS=: file2 — change FS mid-run
topic::linux::awk::multifile::dash-stdin  # awk 'prog' file1 - file2: dash reads stdin between files
```

---

### Pipelines and Shell Integration

```
topic::linux::awk::pipeline::stdin-pipe   # cmd | awk 'prog': awk reads cmd's stdout; most common invocation pattern
topic::linux::awk::pipeline::stdout-pipe  # awk 'prog' | cmd: awk's stdout fed to cmd (sort, uniq, head, etc.)
topic::linux::awk::pipeline::inline-shell # system("cmd"): run shell command; returns exit status; output goes to stdout
topic::linux::awk::pipeline::cmd-substitution # "cmd" | getline var: capture one line of command output into awk variable
topic::linux::awk::pipeline::env-var-in   # ENVIRON["VAR"]: read shell environment variable into awk
topic::linux::awk::pipeline::pass-shell-var # awk -v var="$SHELL_VAR" 'prog': pass shell variable safely into awk via -v
topic::linux::awk::pipeline::v-flag       # -v var=value: set awk variable before BEGIN; multiple -v flags allowed
topic::linux::awk::pipeline::shebang      # shebang: #!/usr/bin/awk -f — make .awk file directly executable
topic::linux::awk::pipeline::fflush-pipeline # fflush() in long-running awk: prevent buffering from stalling downstream pipe
```

---

### GNU awk (gawk) Extensions

```
topic::linux::awk::gawk::vs-posix         # gawk: GNU awk; superset of POSIX awk; most commonly installed awk on Linux
topic::linux::awk::gawk::gensub           # gensub(regex, repl, how, str): returns modified copy; \1 capture groups; how="g" or "N"
topic::linux::awk::gawk::match-array      # match(str, regex, arr): arr[0]=full match, arr[1..n]=capture groups
topic::linux::awk::gawk::patsplit         # patsplit(str, arr, regex [, seps]): field splitting by what matches (not by separator)
topic::linux::awk::gawk::beginfile-endfile # BEGINFILE / ENDFILE: patterns triggered at start/end of each input file
topic::linux::awk::gawk::nextfile         # nextfile: skip to next file (POSIX 2018; available in gawk and mawk)
topic::linux::awk::gawk::rt               # RT: text that matched RS when RS is a regex; complement to $0
topic::linux::awk::gawk::rs-regex         # RS as regex: RS="[,\n]" — split records on multiple patterns
topic::linux::awk::gawk::coprocess        # coprocess: "cmd" |& print / "cmd" |& getline — bidirectional I/O with process
topic::linux::awk::gawk::tcp-socket       # /inet/tcp/0/host/port: gawk network socket as file; HTTP requests without curl
topic::linux::awk::gawk::inplace          # gawk -i inplace 'prog' file: edit file in place (like sed -i)
topic::linux::awk::gawk::include          # @include "file.awk": include another awk source file (gawk only)
topic::linux::awk::gawk::load             # @load "lib": load gawk extension library (.so plugin)
topic::linux::awk::gawk::time             # systime(): current Unix timestamp; mktime(), strftime() for date formatting
topic::linux::awk::gawk::strftime         # strftime(fmt, timestamp): format Unix time; fmt like C strftime
topic::linux::awk::gawk::asort-asorti     # asort(arr): sort values in place; asorti(arr): sort keys; both return count
topic::linux::awk::gawk::array-delete-for # safe delete during for-in: collect keys first, then delete — avoid undefined behavior
topic::linux::awk::gawk::FPAT             # FPAT: regex matching field content (not separator); handles quoted CSV fields
topic::linux::awk::gawk::csv-fpat         # CSV with quoted fields: FPAT='([^,]+)|(\"[^\"]+\")' — field-by-content splitting
topic::linux::awk::gawk::profiling        # gawk --profile=file: output execution profile; identify hot rules
topic::linux::awk::gawk::lint             # gawk --lint: warn about non-portable constructs and common mistakes
```

---

### Portability and Variants

```
topic::linux::awk::portability::posix     # POSIX awk: baseline; all POSIX-conforming awks implement the same core language
topic::linux::awk::portability::mawk      # mawk: fast awk by Mike Brennan; good POSIX compliance; no gawk extensions
topic::linux::awk::portability::nawk      # nawk: "new awk" (Bell Labs); basis for POSIX awk; available on BSD/macOS as awk
topic::linux::awk::portability::macos-awk # macOS: /usr/bin/awk is nawk (BSD); gawk via Homebrew; some gawk extensions absent
topic::linux::awk::portability::shebang-env # portable shebang: #!/usr/bin/env awk -f — finds awk in PATH
topic::linux::awk::portability::avoid-gawk-only # portability: avoid gensub, BEGINFILE, RS regex, coprocess in scripts for non-Linux
topic::linux::awk::portability::one-true-awk # "one true awk" (oawk): original K&R awk; basis for POSIX; limited feature set
topic::linux::awk::portability::busybox-awk # BusyBox awk: reduced feature set; common in containers; avoid advanced features
```

---

### Practical Patterns

Real-world awk one-liners and idioms worth encoding as cards. Each is a
reusable pattern, not just a feature reference.

```
topic::linux::awk::pattern::print-field   # print specific field: awk '{print $2}' — extract column 2 from every line
topic::linux::awk::pattern::last-field    # print last field: awk '{print $NF}' — last field regardless of count
topic::linux::awk::pattern::field-filter  # filter by field value: awk '$3 == "ERROR"' — print lines where field 3 matches
topic::linux::awk::pattern::field-range   # print field range: awk '{for(i=2;i<=NF;i++) printf "%s%s",$i,(i<NF?OFS:ORS)}' — fields 2 to end
topic::linux::awk::pattern::reorder-fields # reorder fields: awk '{print $3, $1, $2}' — emit fields in new order
topic::linux::awk::pattern::csv-parse     # basic CSV: awk -F, '{print $2}' — works for unquoted CSV only
topic::linux::awk::pattern::tsv-parse     # TSV: awk -F'\t' '{print $1}' — tab-delimited input
topic::linux::awk::pattern::sum-column    # sum a column: awk '{sum += $1} END {print sum}' — running total
topic::linux::awk::pattern::average       # average: awk '{s+=$1} END {print s/NR}' — mean of a column
topic::linux::awk::pattern::count-lines   # count lines: awk 'END {print NR}' — equivalent to wc -l but composable
topic::linux::awk::pattern::frequency-map # frequency map: awk '{count[$1]++} END {for(k in count) print count[k], k}' | sort -rn
topic::linux::awk::pattern::dedup         # dedup lines: awk '!seen[$0]++' — print first occurrence of each line; preserve order
topic::linux::awk::pattern::dedup-field   # dedup by field: awk '!seen[$2]++' — first occurrence of each value in field 2
topic::linux::awk::pattern::header-skip   # skip header: awk 'NR>1 {print}' — skip first line of CSV/TSV
topic::linux::awk::pattern::print-header  # add header: awk 'BEGIN{print "Name,Val"} {print}' — prepend header row
topic::linux::awk::pattern::line-range    # print line range: awk 'NR>=10 && NR<=20' — lines 10 to 20 (like sed -n '10,20p')
topic::linux::awk::pattern::between-markers # between markers: awk '/START/,/END/' — inclusive range between patterns
topic::linux::awk::pattern::exclude-marker # between exclusive: awk '/START/{found=1;next} /END/{found=0} found' — body only
topic::linux::awk::pattern::two-file-lookup # two-file lookup: awk 'NR==FNR{map[$1]=$2;next} {print $0, map[$1]}' dict.txt data.txt
topic::linux::awk::pattern::in-place-edit # in-place edit: awk 'prog' file > tmp && mv tmp file — portable in-place approach
topic::linux::awk::pattern::max-min       # max/min of column: awk 'NR==1{m=$1} $1>m{m=$1} END{print m}' — running extremum
topic::linux::awk::pattern::conditional-output # conditional transform: awk '{if($2>100) $2=100; print}' — clamp a value
topic::linux::awk::pattern::multiline-records # multi-line records: RS="" (paragraph mode) — each blank-line-separated block is one record
topic::linux::awk::pattern::extract-between # extract between delimiters: awk -F'"' '{print $2}' — value between first pair of quotes
topic::linux::awk::pattern::printf-table  # aligned table: awk '{printf "%-20s %8.2f\n", $1, $2}' — formatted columnar output
topic::linux::awk::pattern::running-total-reset # running total with reset: track group changes with prev variable, print on change
topic::linux::awk::pattern::pass-var      # pass shell var: awk -v threshold="$LIMIT" '$2 > threshold' — safe injection via -v
```

---

## tr

Character translate/delete/squeeze: the four modes, set semantics and
the length-mismatch rule, escapes, platform differences, and the
canonical one-liners.

### Core Concepts

```
topic::linux::tr::concepts::what-is       # tr: POSIX filter that translates, deletes, or squeezes characters read from stdin, writing to stdout
topic::linux::tr::concepts::stdin-only    # tr reads ONLY stdin — it takes no filename argument; use `tr ... < file` or `cmd | tr ...`
topic::linux::tr::concepts::char-level    # tr operates per character, not per string or line — it cannot match multi-character patterns (use sed for that)
topic::linux::tr::concepts::two-sets      # invocation: `tr SET1 SET2` (translate) or `tr [options] SET1 [SET2]`; SET2 omitted for -d
topic::linux::tr::concepts::no-regex      # SET1/SET2 are character sets, not regular expressions — `.` and `*` are literal (except the [x*n] repeat form)
topic::linux::tr::concepts::streaming     # tr is a streaming filter: constant memory, processes byte-by-byte; suited to huge inputs in a pipeline
```

---

### Translation

```
topic::linux::tr::translate::basic        # `tr 'abc' 'xyz'`: map a→x, b→y, c→z position-by-position across the whole stream
topic::linux::tr::translate::case-upper   # `tr 'a-z' 'A-Z'`: lowercase → uppercase; the canonical case-conversion one-liner
topic::linux::tr::translate::case-lower   # `tr 'A-Z' 'a-z'`: uppercase → lowercase
topic::linux::tr::translate::case-classes # `tr '[:lower:]' '[:upper:]'`: locale-aware case conversion using POSIX classes — safer than a-z for non-ASCII locales
topic::linux::tr::translate::positional   # mapping is strictly positional: the Nth char of SET1 maps to the Nth char of SET2 — order matters
topic::linux::tr::translate::rot13        # ROT13: `tr 'A-Za-z' 'N-ZA-Mn-za-m'` — classic letter-rotation cipher in one line
topic::linux::tr::translate::swap-delimiters # `tr ',' '\t'`: swap one delimiter for another (CSV→TSV) — single-character delimiters only
```

---

### Modes and Flags

```
topic::linux::tr::flags::delete           # -d SET1: delete every character in SET1 from the stream; no SET2 is used
topic::linux::tr::flags::squeeze          # -s SET1: squeeze repeated runs of any char in SET1 down to a single occurrence
topic::linux::tr::flags::complement       # -c / -C: operate on the complement of SET1 (every char NOT in SET1)
topic::linux::tr::flags::complement-c-vs-uppc # -c complements by byte values; -C (GNU) complements by characters — matters in multibyte locales
topic::linux::tr::flags::delete-complement # `tr -dc SET1`: delete everything EXCEPT SET1 — a whitelist filter (e.g. keep only digits)
topic::linux::tr::flags::squeeze-after-translate # `tr SET1 SET2 -s`: with both sets, -s squeezes repeats in SET2's output (translate then squeeze)
topic::linux::tr::flags::squeeze-with-translate # order of operations with -s: translate via SET1→SET2, then squeeze runs of SET2 characters
topic::linux::tr::flags::truncate         # -t / --truncate-set1 (GNU): truncate SET1 to SET2's length instead of extending SET2 — changes mismatch behavior
```

---

### Character Sets and Ranges

```
topic::linux::tr::sets::range             # range: `a-z`, `0-9`, `A-F` — inclusive character range expanded in collation order
topic::linux::tr::sets::class-alpha       # `[:alpha:]`, `[:digit:]`, `[:alnum:]`: POSIX character classes — locale-aware, preferred over literal ranges
topic::linux::tr::sets::class-space       # `[:space:]` (all whitespace) vs `[:blank:]` (space + tab only) — pick deliberately
topic::linux::tr::sets::class-other       # other classes: `[:upper:]`, `[:lower:]`, `[:punct:]`, `[:cntrl:]`, `[:print:]`, `[:graph:]`, `[:xdigit:]`
topic::linux::tr::sets::class-in-set2     # in SET2 only `[:upper:]`/`[:lower:]` are valid (for case mapping); other classes in SET2 are an error
topic::linux::tr::sets::repeat            # `[x*n]`: repeat character x, n times in SET2 to pad it to SET1's length (`[x*]` fills to match)
topic::linux::tr::sets::equiv             # `[=c=]`: equivalence class — all characters equivalent to c under the locale's collation (e.g. accented variants)
topic::linux::tr::sets::literal-brackets  # `[` and `]` are literal unless part of `[:class:]`, `[=equiv=]`, or `[x*n]` — no general bracket-set syntax like regex
topic::linux::tr::sets::quote-sets        # always single-quote sets in the shell: `tr '[:space:]' ' '` — brackets and ranges would otherwise be glob-expanded
```

---

### Escape Sequences

```
topic::linux::tr::escape::newline         # `\n` newline, `\t` tab, `\r` carriage return, `\f` form feed, `\v` vertical tab — C-style escapes in sets
topic::linux::tr::escape::backslash       # `\\` a literal backslash; `\'` and `\"` for quotes inside sets
topic::linux::tr::escape::octal           # `\nnn`: a character by octal value (e.g. `\047` is a single quote, `\0` is NUL) — tr uses octal, not hex
topic::linux::tr::escape::null            # `tr -d '\0'`: strip NUL bytes; `tr '\n' '\0'` to NUL-delimit lines for `xargs -0`
topic::linux::tr::escape::no-hex          # tr has NO `\xNN` hex escape — use octal `\nnn` or a `$'...'` shell C-string to inject a byte
```

---

### Set-Length Semantics

```
topic::linux::tr::length::set2-shorter    # SET2 shorter than SET1: SET2's LAST character is repeated to pad it (GNU default) — surprising; many chars map to one
topic::linux::tr::length::set2-longer     # SET2 longer than SET1: the extra trailing characters of SET2 are ignored
topic::linux::tr::length::truncate-flag   # `-t`: instead of padding SET2, truncate SET1 to SET2's length — only the first matching chars are translated
topic::linux::tr::length::delete-ignores-set2 # with -d, SET2 is ignored entirely (and usually an error if given alongside without -s)
topic::linux::tr::length::delete-and-squeeze # `tr -ds SET1 SET2`: delete SET1 chars AND squeeze SET2 runs — the one case where -d takes two sets
topic::linux::tr::length::posix-vs-gnu-pad # padding behavior (repeat last char) is the GNU/BSD norm; relying on it is fragile — make sets equal length explicitly
```

---

### Shell Pipeline Patterns

```
topic::linux::tr::patterns::uppercase     # `echo hi | tr a-z A-Z`: quick case conversion in a pipeline
topic::linux::tr::patterns::strip-cr      # `tr -d '\r' < dos.txt`: strip carriage returns — a minimal dos2unix
topic::linux::tr::patterns::squeeze-spaces # `tr -s ' '`: collapse runs of spaces to one — normalize spacing before cut/awk
topic::linux::tr::patterns::squeeze-blank-lines # `tr -s '\n'`: collapse blank lines (runs of newlines) to a single newline
topic::linux::tr::patterns::delete-nonprint # `tr -cd '[:print:]\n'`: delete non-printable bytes, keeping printable chars and newlines — sanitize text
topic::linux::tr::patterns::keep-digits   # `tr -dc '0-9'`: keep only digits (whitelist) — extract a numeric string from noisy input
topic::linux::tr::patterns::words-per-line # `tr -s ' ' '\n' < file`: split on spaces into one word per line — feed `sort | uniq -c` word frequency
topic::linux::tr::patterns::spaces-to-newlines # `tr ' ' '\n'`: turn a space-separated list into a newline-separated list
topic::linux::tr::patterns::random-string # `tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 16`: generate a random alphanumeric string
topic::linux::tr::patterns::path-split    # `tr ':' '\n' <<< "$PATH"`: split a colon-separated variable for readable listing
topic::linux::tr::patterns::trailing-newline # tr alone won't add a final newline; combine with printf/echo if the output needs one
```

---

### Platform Differences

```
topic::linux::tr::platform::gnu-vs-bsd    # GNU tr (Linux) vs BSD tr (macOS): GNU has -C, -t, long options, and `[x*n]`; BSD syntax and class handling differ
topic::linux::tr::platform::bsd-ranges    # BSD/macOS tr: bracket-expression and range handling differs subtly; `[:class:]` is supported but test before relying on it
topic::linux::tr::platform::macos-brew    # GNU coreutils on macOS: `brew install coreutils` installs GNU tr as `gtr` for portable GNU behavior
topic::linux::tr::platform::locale-effect # LC_CTYPE / LC_COLLATE affect classes, ranges, and equivalence; set `LC_ALL=C` for deterministic byte-wise behavior
topic::linux::tr::platform::c-locale-bytes # `LC_ALL=C tr ...`: treat input as raw bytes — avoids "Illegal byte sequence" errors on invalid UTF-8 (common on macOS)
```

---

### Alternatives and Comparisons

```
topic::linux::tr::alt::sed-y              # `sed 'y/abc/xyz/'`: sed's transliterate command — like tr translate but works on files and within a sed script
topic::linux::tr::alt::sed-substitute     # `sed 's/.../.../'`: use sed when you need multi-character patterns or regex — tr is character-only
topic::linux::tr::alt::awk-functions      # awk `toupper()`, `tolower()`, `gsub()`: field-aware transforms tr cannot do
topic::linux::tr::alt::bash-case          # bash `${var^^}` / `${var,,}`: shell-native upper/lowercase — no subprocess, but bash 4+ only
topic::linux::tr::alt::dos2unix           # `dos2unix` / `tr -d '\r'`: dedicated CRLF tool vs the tr one-liner; dos2unix also handles BOM and modes
topic::linux::tr::alt::iconv              # `iconv -f .. -t ..`: character-ENCODING conversion (UTF-8↔Latin-1); tr maps code points, not encodings
topic::linux::tr::alt::cut                # `cut`/`paste`: field extraction by delimiter — often paired with `tr -s` to normalize delimiters first
```

---

## wc

Counting semantics — newlines vs lines, bytes vs characters — flags,
output format, platform differences, and pipeline patterns.

### Core Concepts

```
topic::linux::wc::concepts::what-is       # wc: POSIX utility; counts newlines, words, bytes (and optionally characters and max line length)
topic::linux::wc::concepts::default-output # default (no flags): prints three columns — newline count, word count, byte count — then the filename
topic::linux::wc::concepts::column-order  # column order: always printed as lines words bytes (chars) regardless of which flags are given
topic::linux::wc::concepts::stdin         # stdin: reads from stdin when no file arguments; result has no filename column
topic::linux::wc::concepts::posix         # POSIX defines: -l, -w, -c, -m; -L and long options are GNU extensions
```

---

### Flags and Options

```
topic::linux::wc::flags::lines            # -l / --lines (GNU): count newlines; each newline increments the count; NOT the number of visible lines
topic::linux::wc::flags::words            # -w / --words (GNU): count whitespace-delimited tokens; any sequence of non-whitespace characters
topic::linux::wc::flags::bytes            # -c / --bytes (GNU): count bytes in the file; locale-independent; measures raw file size
topic::linux::wc::flags::chars            # -m / --chars (GNU): count characters; locale-aware; differs from -c for multibyte encodings (UTF-8)
topic::linux::wc::flags::max-line         # -L / --max-line-length (GNU): print length of the longest line; useful for detecting wide lines
topic::linux::wc::flags::combining        # combining flags: wc -lw file prints only line and word counts; columns appear in fixed order
topic::linux::wc::flags::files0-from      # --files0-from=FILE (GNU): read NUL-delimited filenames from FILE; handles filenames with spaces/newlines
```

---

### Counting Semantics

```
topic::linux::wc::semantics::newline-count # -l counts newlines not lines: a file "a\nb\nc" with no trailing newline gives 2, not 3
topic::linux::wc::semantics::no-trailing-newline # no-trailing-newline gotcha: last "line" not counted unless it ends with \n; POSIX text files require trailing \n
topic::linux::wc::semantics::word-definition # word: a maximal non-empty sequence of non-whitespace characters; whitespace = space, tab, newline, etc.
topic::linux::wc::semantics::empty-file   # empty file: all counts are 0; no error; wc /dev/null gives "0 0 0"
topic::linux::wc::semantics::bytes-vs-chars # -c vs -m: for pure ASCII they are identical; for UTF-8, one character may be 2–4 bytes; -m gives logical char count
topic::linux::wc::semantics::binary-files # binary files: -c gives accurate byte count; -l counts 0x0A bytes (newlines); -w gives meaningless result
topic::linux::wc::semantics::whitespace-only # whitespace-only file: -l counts newlines correctly; -w = 0 (no words); -c = byte count of whitespace
```

---

### Input Sources and Output Format

```
topic::linux::wc::io::single-file         # single file: wc [flags] file — output: count(s) and filename on one line
topic::linux::wc::io::multiple-files      # multiple files: wc [flags] f1 f2 — per-file line per file plus a "total" summary line
topic::linux::wc::io::total-line          # total line: last line of multi-file output; sum of all per-file counts; label is "total"
topic::linux::wc::io::stdin-pipe          # stdin / pipe: `cmd | wc -l` — no filename in output; single count on stdout
topic::linux::wc::io::glob                # glob expansion: `wc -l *.log` — shell expands glob; wc receives multiple filenames; total line added
topic::linux::wc::io::output-alignment    # output alignment: counts are right-aligned in fixed-width columns; widths scale with the largest value
topic::linux::wc::io::redirect            # redirect trick: `wc -l < file` — reads via stdin redirect; suppresses filename in output
```

---

### Shell Pipeline Patterns

```
topic::linux::wc::patterns::count-lines   # count lines in file: wc -l file — most common use; script/log line counting
topic::linux::wc::patterns::count-output  # count command output lines: cmd | wc -l — e.g., ls | wc -l to count files in directory
topic::linux::wc::patterns::file-size     # file size in bytes: wc -c file — alternative to stat when only byte count is needed
topic::linux::wc::patterns::count-matches # count grep matches: grep pattern file | wc -l — equivalent to grep -c; grep -c is faster
topic::linux::wc::patterns::count-files   # count files recursively: find . -type f | wc -l — total file count in directory tree
topic::linux::wc::patterns::strip-whitespace # strip leading whitespace from count: wc -l file | awk '{print $1}' or tr -d ' '
topic::linux::wc::patterns::check-empty   # check if file is empty: [ $(wc -c < file) -eq 0 ] — test byte count is zero
topic::linux::wc::patterns::response-size # measure HTTP response: curl -s url | wc -c — byte count of response body
topic::linux::wc::patterns::pipeline-words # count words in output: some-cmd | wc -w — e.g., word count of a generated report
```

---

### Platform Differences

```
topic::linux::wc::platform::gnu-vs-bsd    # GNU wc (Linux) vs BSD wc (macOS): GNU has long options; BSD output has leading spaces; minor format differences
topic::linux::wc::platform::macos-output  # macOS/BSD output: counts padded with leading spaces (e.g., "      42"); GNU trims to minimal width
topic::linux::wc::platform::long-options  # long options GNU-only: --lines, --words, --bytes, --chars, --max-line-length; not available on macOS by default
topic::linux::wc::platform::macos-brew    # GNU coreutils on macOS: brew install coreutils; installs as gwc; provides GNU behavior
topic::linux::wc::platform::files0-from-gnu # --files0-from: GNU only; no BSD equivalent; use xargs -0 wc as portable alternative
```

---

### Alternatives and Comparisons

```
topic::linux::wc::alt::grep-c             # grep -c pattern file: count matching lines directly; faster than grep pattern | wc -l; no subprocess
topic::linux::wc::alt::awk-nr             # awk 'END{print NR}' file: count lines; NR is number of records; more flexible for conditional counting
topic::linux::wc::alt::awk-nf             # awk '{words+=NF} END{print words}' file: count words with awk; can apply per-line conditions
topic::linux::wc::alt::find-size          # find . -name "*.log" -printf "%s\n" | awk '{s+=$1}END{print s}': total bytes of matching files vs wc -c
topic::linux::wc::alt::stat               # stat --printf="%s" file: get byte count without reading file content; faster than wc -c for large files
topic::linux::wc::alt::nl                 # nl / cat -n: number lines (display); not counting; different purpose from wc -l
topic::linux::wc::alt::ripgrep            # rg --count: count matching lines per file with ripgrep; faster than grep | wc -l on large corpora
```

---

## Files and Paths

```
topic::linux::cp::recursive               # cp -r src dst — recursive copy; trailing-slash semantics: cp -r src/ dst copies contents
topic::linux::cp::preserve                # -a archive = -rp + links/attrs — THE flag for faithful copies; -p perms/times only
topic::linux::cp::clobber                 # -i ask, -n never overwrite, -f force; -u only if newer; cp is silent-overwrite by default
topic::linux::cp::advanced                # --reflink=auto CoW copy (btrfs/xfs), --sparse, -t target-dir for xargs, -v verbose
topic::linux::cp::usage                   # cp src dst — copy a file; dst is a new name or a directory; cp f1 f2 dir/ copies several files into dir
topic::linux::mv::semantics               # same-FS mv = atomic rename (fast, safe); cross-FS = copy + delete (slow, interruptible)
topic::linux::mv::flag                    # -i interactive, -n no-clobber, -v; -t dir for xargs; --backup=numbered keeps replaced files
topic::linux::rm::flag                    # -r recursive, -f no-prompt-no-error, -i each / -I once for >3 files; -v show victims
topic::linux::rm::safety                  # rm -- "$var" guards leading dash; --preserve-root default; no trash — gone is gone; check variable before rm -rf "$dir"
topic::linux::mkdir::usage                # mkdir dir [dir…] — create directories; fails if one exists or its parent is missing (-p fixes both)
topic::linux::mkdir::parents              # mkdir -p a/b/c — create chain, idempotent (no error if exists); -m 750 mode at creation
topic::linux::ln::hard-vs-sym             # hard link = same inode (same FS only, survives target rename); ln -s = path pointer (can dangle, crosses FS)
topic::linux::ln::usage                   # ln -s TARGET LINKNAME (target first!); -f replace; -n don't follow existing dir link; readlink -f resolves
topic::linux::touch::usage                # create empty file / update mtime+atime; -c no-create; -d/-t set explicit time; -r copy time from ref
topic::linux::chmod::octal-symbolic       # chmod 644/755/600 or u+x,g-w,o= — octal for absolute, symbolic for incremental
topic::linux::chmod::recursive-X          # chmod -R u+rwX,go+rX dir — capital X: execute only for dirs (and already-executable files)
topic::linux::chmod::special              # chmod 4755 SUID, 2775 SGID dir, 1777 sticky (/tmp); see perm::special-bits for the model
topic::linux::chown::usage                # chown user:group file; -R recursive; -h affect symlink itself; --reference=other copies ownership
topic::linux::stat::metadata              # stat file — inode, size, blocks, perms in octal, owner, atime/mtime/ctime; the truth behind ls
topic::linux::stat::format                # stat -c '%s %U %a %n' — scriptable fields (size, owner, octal perms, name); -f for filesystem stats
topic::linux::stat::times                 # mtime content changed, ctime metadata changed, atime read (often relatime-throttled)
topic::linux::file::magic                 # file NAME — type detection by magic bytes, not extension; ELF/script/text/archive at a glance
topic::linux::file::flag                  # -i MIME type, -b brief (no filename), -L follow symlinks; file - reads stdin
topic::linux::du::usage                   # du -sh dir — total size; -h human, -s summary, --max-depth=1 per-subdir breakdown, -x stay on one FS
topic::linux::du::sort-recipe             # du -sh * | sort -h — biggest directories last; the disk-full first responder
topic::linux::du::apparent                # du = disk blocks used; --apparent-size = file lengths; sparse files and dedup make them differ
topic::linux::df::usage                   # df -h — mounted filesystems with used/avail; -T show fstype; -i inode usage (inode-full class of outage)
topic::linux::df::gotchas                 # df full but du small → deleted-but-open file (lsof | grep deleted); overlay/tmpfs rows confuse totals
topic::linux::ncdu::usage                 # ncdu — interactive du: navigate with arrows, d delete, g graph; ncdu -o dump / -f load for offline analysis
topic::linux::basename::usage             # basename /a/b/f.txt → f.txt; basename f.txt .txt strips suffix; pure-bash twin ${path##*/}
topic::linux::dirname::usage              # dirname /a/b/f.txt → /a/b; pure-bash twin ${path%/*}; cd "$(dirname "$0")" script idiom
topic::linux::realpath::usage             # realpath file — absolute canonical path, symlinks and . .. resolved; --relative-to=base; readlink -f equivalent
topic::linux::which::usage                # which cmd — first executable match in PATH; -a all matches; sees only files, NOT aliases/builtins/functions
topic::linux::type::usage                 # type cmd — how bash resolves it: alias/function/builtin/file; -a all candidates; -t terse kind
topic::linux::type::vs-which              # type (builtin, sees shell state) beats which (external, PATH only); command -v is the POSIX scripting form
```

---

## Archives and Compression

```
topic::linux::tar::create-extract         # tar -czf out.tar.gz dir/ (create+gzip), -xzf (extract), -tzf (list); -f FILE must be last flag before name
topic::linux::tar::compression-flags      # -z gzip, -j bzip2, -J xz, --zstd; -a picks by extension on create; modern tar auto-detects on extract
topic::linux::tar::selection              # -C dir change into dir first; --exclude='*.log' (before paths!); --exclude-vcs; -p preserve perms (default as root)
topic::linux::tar::streaming              # tar czf - dir | ssh host 'tar xzf - -C /dst' — pipe archives across machines without temp files
topic::linux::tar::gotchas                # leading / stripped by default (relative extract); tarbomb = archive without a top dir — tar tf first
topic::linux::gzip::usage                 # gzip file → file.gz (replaces original!); -k keep; -d / gunzip decompress; -1..-9 speed/ratio
topic::linux::gzip::stream                # gzip -c > f.gz, zcat/zless/zgrep read compressed without extracting; single-stream (no random access)
topic::linux::gzip::single-file           # gzip compresses ONE file — no archiving; directories need tar first (hence .tar.gz)
topic::linux::bzip2::usage                # bzip2 file → file.bz2 (Burrows–Wheeler; replaces original, -k keep); bunzip2 = bzip2 -d; bzcat = bzip2 -dc; -1..-9
topic::linux::zstd::what                  # zstd — modern default: gzip-class speed with much better ratios; .zst; kernel, apt, container layers use it
topic::linux::zstd::usage                 # zstd file / unzstd / zstdcat; levels -1..-19 (--ultra -22); -T0 all cores; --long for big files
topic::linux::xz::usage                   # xz file / unxz / xzcat; best ratio, slowest compress; -9e max; -T0 threads; .tar.xz = distro source standard
topic::linux::xz::tradeoff                # choose: gzip = universal, zstd = speed+ratio sweet spot, xz = max ratio for archives written once
topic::linux::zip::usage                  # zip -r out.zip dir — archive+compress in one (Windows-friendly); -e password, -9 level, -x exclude
topic::linux::zip::random-access          # zip compresses per-file — extract/list single members cheaply (unlike .tar.gz whole-stream)
topic::linux::unzip::usage                # unzip file.zip; -l list, -d dest dir, -o overwrite, -p pipe member to stdout, -j flatten paths
```

---

## Processes and Jobs

```
topic::linux::ps::styles                  # ps aux (BSD style) vs ps -ef (POSIX) — everyone's two defaults; axjf / -ejH for tree
topic::linux::ps::custom-output           # ps -eo pid,ppid,user,%cpu,%mem,etime,cmd --sort=-%mem — exact columns, sorted; script-friendly
topic::linux::ps::filter                  # ps -C name (by command), -p PID, -u user; pgrep is usually cleaner for matching
topic::linux::ps::stat-codes              # STAT column: R running, S sleep, D uninterruptible I/O (can't be killed!), Z zombie, T stopped; < + s l flags
topic::linux::top::usage                  # top — live, sorted view of processes and system load; q quit, refreshes every 3 s (-d to change)
topic::linux::top::interactive            # keys: k kill, r renice, 1 per-CPU, M/P sort mem/cpu, c full cmdline, e/E units, W save config
topic::linux::top::header                 # read top-down: load avg → tasks → %Cpu us/sy/ni/id/wa/st → Mem/Swap; wa high = disk-bound
topic::linux::top::batch                  # top -b -n1 — batch mode for scripts/logging; -p PID watch specific processes
topic::linux::htop::usage                 # htop — scrollable, colored top; F3 search, F4 filter, F5 tree, F9 kill, F2 setup, Space tag multiple
topic::linux::btop::usage                 # btop — modern TUI monitor: CPU/mem/net/disk graphs, mouse support, themes; htop's flashier successor
topic::linux::free::usage                 # free -h — memory and swap totals in human units; read the available column, not free; -s N repeat
topic::linux::kill::signals               # kill = send signal, not "kill": default TERM (15); -9 KILL uncatchable last resort; -HUP reload daemons; -l list
topic::linux::kill::targets               # kill PID, kill %1 (job), kill -- -PGID (whole process group); kill -0 PID = existence/permission probe
topic::linux::kill::term-vs-kill          # always TERM first (cleanup handlers run), KILL only if hung; KILL can't touch D-state processes
topic::linux::pkill::usage                # pkill pattern — signal by name match; -f match full cmdline; -u user; -x exact; danger: over-broad patterns
topic::linux::killall::usage              # killall name — signal by EXACT process name; -i confirm, -w wait for death; (on Solaris killall kills everything!)
topic::linux::pgrep::usage                # pgrep -f pattern — PIDs by cmdline match; -l with names, -c count, -u user, -n newest, -o oldest, -a full line
topic::linux::pgrep::scripting            # if pgrep -x nginx >/dev/null — the idiomatic "is it running" test; safer than ps | grep
topic::linux::lsof::files                 # lsof -p PID (what a process has open), +D /dir (who uses this tree), lsof /file — who holds it
topic::linux::lsof::network               # lsof -i :443 / -i tcp@host — sockets by port/host; -nP skip DNS/port-name lookups for speed
topic::linux::lsof::deleted               # lsof +L1 / | grep deleted — open-but-deleted files still eating disk; restart holder to reclaim
topic::linux::fuser::usage                # fuser -mv /mnt — PIDs using a mount (umount busy!); fuser -k /path kills them; -n tcp 80 for ports
topic::linux::strace::attach              # strace -p PID (attach live) / strace cmd; -f follow forks — where is it stuck, what does it read?
topic::linux::strace::filter              # -e trace=file / network / openat,connect — reduce firehose to the syscall family you care about
topic::linux::strace::summary             # -c — syscall count/time table (profile); -T per-call time, -tt timestamps, -o file, -s 200 longer strings
topic::linux::strace::use-cases           # which config file does it ACTUALLY read (openat), why ENOENT/EACCES, what does it connect to; heavy overhead — not for prod loops
topic::linux::ltrace::usage               # ltrace cmd — library calls (libc level) vs strace's syscalls; -c summary; dynamic binaries only
topic::linux::time::keyword-vs-binary     # `time cmd` = shell keyword (real/user/sys); /usr/bin/time -v = maxrss, page faults, context switches
topic::linux::time::interpret             # real = wall clock, user = CPU in userspace, sys = CPU in kernel; user+sys >> real means multicore
topic::linux::nice::usage                 # nice -n 10 cmd — start with lower CPU priority (-20 highest..19 lowest); only root may go below 0
topic::linux::renice::usage               # renice 5 -p PID / -u user — change running priority; non-root can only lower priority (raise value)
topic::linux::ionice::usage               # ionice -c2 -n7 cmd / -c3 (idle) — I/O priority classes; pair with nice for backups that don't hurt prod
topic::linux::watch::usage                # watch -n2 cmd — rerun every 2s full-screen; -d highlight diffs, -e exit on error, -g exit on change; quote pipelines
topic::linux::job-control::model          # shell job control: & background, Ctrl-Z SIGTSTP suspend, session + process group decide who gets SIGHUP at logout
topic::linux::job-control::ampersand      # cmd & — run in background; $! = its PID; wait [PID] collects exit status; still dies with the terminal (SIGHUP)
topic::linux::job-control::detach-recipe  # survive logout: nohup cmd & | disown after the fact | setsid | tmux — pick by whether you planned ahead
topic::linux::jobs::usage                 # jobs — list shell jobs; %1 %% (current) %- (previous) job specs; -l adds PIDs
topic::linux::fg::usage                   # fg %1 — bring job to foreground (reattach to keyboard/signals)
topic::linux::bg::usage                   # bg %1 — resume a Ctrl-Z-suspended job in the background (it keeps running, detached from keyboard)
topic::linux::nohup::usage                # nohup cmd & — immune to SIGHUP, output to nohup.out unless redirected; the plan-ahead detach
topic::linux::disown::usage               # disown %1 — drop job from shell's table (no SIGHUP at exit); -h keep listed but HUP-immune; the after-the-fact nohup
```

---

## Terminal Multiplexers

`tmux` has its own full section below; `screen` remains the minimal-box
and serial-console fallback.

```
topic::linux::screen::usage               # screen -S name / -r reattach / -x shared view; Ctrl-a prefix, d detach, c new window
topic::linux::screen::detached            # screen -dmS name cmd — start detached from scripts; -L logging; the pre-tmux standard, still on minimal boxes
topic::linux::screen::vs-tmux             # tmux: cleaner model, scriptable, panes, formats; screen: ubiquitous on old/minimal systems, serial console (screen /dev/ttyUSB0)
```

---

## tmux

The terminal multiplexer in full: server/client model, sessions,
windows, panes, copy mode, buffers, the command language, scripting,
configuration, status line, targets/formats, and plugins. Targets
tmux 3.x.

### Mental Model and Architecture

```
topic::linux::tmux::model::what-is        # tmux: terminal multiplexer; run many terminals in one screen, detach and reattach, persist sessions across disconnects
topic::linux::tmux::model::server-client  # server/client model: first tmux command spawns a background server; clients attach to it; sessions outlive any client
topic::linux::tmux::model::hierarchy      # hierarchy: server → sessions → windows → panes; a pane is one pseudo-terminal running one program (usually a shell)
topic::linux::tmux::model::session        # session: a collection of windows with one shared "current" window; the unit you attach to and detach from
topic::linux::tmux::model::window         # window: a single full-screen layout of one or more panes; like a tab in the terminal
topic::linux::tmux::model::pane           # pane: a rectangular split of a window running its own pseudo-terminal (pty) and process
topic::linux::tmux::model::detach-attach  # detach/attach: a client can detach (Prefix d) leaving the session running; reattach later, even from another terminal
topic::linux::tmux::model::persistence    # persistence: processes keep running after detach or SSH disconnect because they live in the server, not the client
topic::linux::tmux::model::vs-screen      # tmux vs GNU screen: tmux has a cleaner client/server split, scriptable command language, vertical+horizontal splits, formats
topic::linux::tmux::model::vs-terminal-tabs # vs terminal-emulator tabs: tmux tabs/splits survive SSH drops and are scriptable; emulator tabs are local and die with the connection
topic::linux::tmux::model::socket         # server socket: sessions grouped by a Unix socket ($TMUX points to it); -L name / -S path select alternate servers
```

---

### The Prefix Key and Key Bindings

```
topic::linux::tmux::prefix::concept       # prefix key: a leader keystroke that precedes tmux commands so they don't collide with the program in the pane
topic::linux::tmux::prefix::default       # default prefix: Ctrl-b (C-b); press it, release, then the command key (e.g. C-b c to create a window)
topic::linux::tmux::prefix::remap-ctrl-a  # common remap: set -g prefix C-a; unbind C-b; many users pick C-a for ergonomics (conflicts with readline start-of-line)
topic::linux::tmux::prefix::send-prefix   # send-prefix: bound to prefix-prefix (e.g. C-a C-a) to send a literal prefix keystroke to the inner program (nested tmux)
topic::linux::tmux::keys::bind            # bind-key (bind): map a key to a command; bind-key c new-window; -n binds without the prefix; -r allows repeat
topic::linux::tmux::keys::unbind          # unbind-key (unbind): remove a key binding; unbind '"' to reclaim a default split key
topic::linux::tmux::keys::repeat          # -r repeat flag: key can be pressed repeatedly within repeat-time (default 500ms) without re-pressing the prefix (e.g. resize)
topic::linux::tmux::keys::key-tables      # key tables: prefix table (default), root table (-n, no prefix), copy-mode tables; -T selects which table a binding lives in
topic::linux::tmux::keys::list-keys       # list-keys (lsk) / Prefix ?: show all current key bindings; the canonical way to discover or verify a binding
topic::linux::tmux::keys::no-prefix       # root-table bindings: bind -n maps keys with no prefix (e.g. M-Left to switch pane); convenient but risks clashing with apps
```

---

### Sessions

```
topic::linux::tmux::session::new          # new-session (new): tmux new -s name; create and attach; -d creates detached; -A attaches if it already exists
topic::linux::tmux::session::attach       # attach-session (attach / a): tmux a -t name; attach a client to an existing session; -d detaches other clients first
topic::linux::tmux::session::detach       # detach-client (Prefix d): detach the current client, leaving the session and its processes running in the server
topic::linux::tmux::session::list         # list-sessions (ls) / Prefix s: show sessions; the picker (Prefix s) lets you switch interactively between them
topic::linux::tmux::session::switch       # switch-client (Prefix s / :switch-client -t): move a client to another session without detaching
topic::linux::tmux::session::rename       # rename-session (Prefix $): give the current session a meaningful name for easier targeting and status display
topic::linux::tmux::session::kill         # kill-session (:kill-session -t name): destroy a session and all its windows/panes; kill-server tears down everything
topic::linux::tmux::session::grouped      # grouped sessions (new -t existing): share the same window set but track their own current window; useful for multi-monitor
topic::linux::tmux::session::nested       # nested sessions: tmux inside tmux (e.g. local + remote); use send-prefix or a different prefix to target the inner server
topic::linux::tmux::session::last         # last-session (Prefix L): jump back to the previously attached session; toggles between two sessions quickly
```

---

### Windows

```
topic::linux::tmux::window::new           # new-window (Prefix c): create a window in the current session; -n names it; opens in the current or specified path
topic::linux::tmux::window::rename        # rename-window (Prefix ,): name a window; combine with automatic-rename off to keep custom names sticky
topic::linux::tmux::window::select-index  # select by index (Prefix 0-9): jump to window N; base-index option controls whether numbering starts at 0 or 1
topic::linux::tmux::window::next-prev     # next/previous (Prefix n / Prefix p): cycle forward/back through windows; Prefix l jumps to the last-active window
topic::linux::tmux::window::choose        # choose-window (Prefix w): interactive tree of sessions/windows/panes to preview and select
topic::linux::tmux::window::move-swap     # move-window / swap-window: renumber or reorder windows; move-window -r renumbers to close index gaps
topic::linux::tmux::window::kill          # kill-window (Prefix &): close the window and all its panes (with confirmation prompt by default)
topic::linux::tmux::window::link          # link-window: show the same window in another session; changes are shared; unlink-window removes the link
topic::linux::tmux::window::auto-rename   # automatic-rename: window name follows the running program by default; turn off to keep manual rename-window names
topic::linux::tmux::window::monitor       # monitor-activity / monitor-silence: flag a window in the status line when it produces output or goes quiet
topic::linux::tmux::window::renumber      # renumber-windows on: auto-renumber remaining windows when one closes so indices stay contiguous
```

---

### Panes

```
topic::linux::tmux::pane::split-horizontal # split-window -h (Prefix %): split left/right (side-by-side); -h means the divider is vertical, panes are horizontal neighbors
topic::linux::tmux::pane::split-vertical  # split-window -v (Prefix "): split top/bottom (stacked); default direction if neither -h nor -v is given
topic::linux::tmux::pane::navigate        # select-pane (Prefix arrow / Prefix o): move focus between panes; Prefix ; toggles to the last-active pane
topic::linux::tmux::pane::navigate-vim    # vim-style navigation: bind h/j/k/l to select-pane -L/-D/-U/-R; a near-universal custom binding
topic::linux::tmux::pane::resize          # resize-pane (Prefix + arrow, with -r repeat): grow/shrink a pane; resize-pane -Z is the zoom toggle
topic::linux::tmux::pane::zoom            # zoom (Prefix z): toggle the current pane to full-window and back; a fast focus mechanism (tmux 1.8+)
topic::linux::tmux::pane::layouts         # layouts (Prefix Space cycles): even-horizontal, even-vertical, main-horizontal, main-vertical, tiled; select-layout applies one
topic::linux::tmux::pane::break           # break-pane (Prefix !): move the current pane out into its own new window
topic::linux::tmux::pane::join            # join-pane / move-pane: pull a pane from another window into this one (join-pane -s src -t dst); the inverse of break-pane
topic::linux::tmux::pane::swap            # swap-pane (Prefix { / }): exchange the current pane with the previous/next pane in the layout
topic::linux::tmux::pane::kill            # kill-pane (Prefix x): close the focused pane (with confirmation); the pane's process receives SIGHUP
topic::linux::tmux::pane::sync            # synchronize-panes: type once, send the same keystrokes to all panes in the window (setw synchronize-panes on); great for fleet ops
topic::linux::tmux::pane::display-number  # display-panes (Prefix q): briefly overlay pane numbers; press a number to jump to that pane
topic::linux::tmux::pane::title           # pane title / border format: pane-border-status and pane-border-format show a per-pane label on the divider
```

---

### Copy Mode and Scrollback

```
topic::linux::tmux::copy::enter           # copy mode (Prefix [): enter scrollback/selection mode to review history and copy text; q or Escape exits
topic::linux::tmux::copy::mode-keys       # mode-keys vi|emacs: set the key bindings inside copy mode; setw -g mode-keys vi gives vi-style motions
topic::linux::tmux::copy::scroll          # scrolling: PageUp/Pagedown, Ctrl-u/Ctrl-d, and vi motions (g / G for top/bottom) navigate the scrollback buffer
topic::linux::tmux::copy::selection       # start selection: v (vi) or Space begins a selection; extend with motions; y (vi) or Enter copies and exits
topic::linux::tmux::copy::copy-pipe       # copy-pipe: pipe the selection to a shell command (e.g. pbcopy, xclip, wl-copy) to reach the system clipboard (tmux 2.4+)
topic::linux::tmux::copy::search          # incremental search: / and ? search forward/back in copy mode; n / N repeat; useful for hunting log output
topic::linux::tmux::copy::history-limit   # history-limit: scrollback line count per pane (default 2000); set higher in .tmux.conf; applies to newly created panes only
topic::linux::tmux::copy::clear-history   # clear-history (:clear-history): drop a pane's scrollback to reclaim memory
topic::linux::tmux::copy::rectangle       # rectangle-toggle (Ctrl-v / v in some configs): switch to columnar block selection inside copy mode
topic::linux::tmux::copy::mouse-select    # mouse selection: with mouse on, dragging enters copy mode and selects; release copies to a tmux buffer
```

---

### Buffers and Copy/Paste

```
topic::linux::tmux::buffer::concept       # paste buffers: tmux keeps its own stack of copy buffers, independent of the system clipboard
topic::linux::tmux::buffer::paste         # paste-buffer (Prefix ]): paste the most recent tmux buffer into the current pane
topic::linux::tmux::buffer::list          # list-buffers / choose-buffer (Prefix =): browse and pick from the buffer stack to paste an older selection
topic::linux::tmux::buffer::set-save      # set-buffer / save-buffer / load-buffer: manipulate buffers from the command line; bridge files and buffers
topic::linux::tmux::buffer::system-clipboard # system clipboard bridge: copy-pipe to pbcopy (macOS), xclip/xsel (X11), wl-copy (Wayland) to sync with the OS clipboard
topic::linux::tmux::buffer::osc52         # OSC 52: set-clipboard on lets tmux push copies to the terminal's clipboard over the escape sequence — works across SSH
```

---

### The Command Language

```
topic::linux::tmux::cmd::concept          # command language: everything tmux does is a command (new-window, split-window, set-option); keys and config just invoke them
topic::linux::tmux::cmd::from-shell       # from the shell: `tmux <command>` runs against the server; e.g. tmux new-session -d -s work; scripts drive tmux this way
topic::linux::tmux::cmd::command-prompt   # command prompt (Prefix :): type a tmux command interactively inside a running session, like Vim's : command line
topic::linux::tmux::cmd::aliases          # command aliases: most commands have short forms (new, neww, splitw, lsw, selectp, killp); handy in bindings and scripts
topic::linux::tmux::cmd::multiple         # multiple commands: separate with ; (escaped in shell) or use \; between commands in a single tmux invocation
topic::linux::tmux::cmd::run-shell        # run-shell (run): execute a shell command from tmux; used in bindings and to feed output into tmux logic
topic::linux::tmux::cmd::if-shell         # if-shell: conditionally run tmux commands based on a shell command's exit status; used for version/OS-specific config
topic::linux::tmux::cmd::display-message  # display-message (display): print a (formatted) message in the status line; -p prints to stdout for scripting
topic::linux::tmux::cmd::send-keys        # send-keys: inject keystrokes into a pane as if typed; the backbone of scripting REPLs and automation (send-keys 'cmd' Enter)
topic::linux::tmux::cmd::capture-pane     # capture-pane (-p): dump a pane's contents to stdout/a buffer; scrape output for scripts or logging
topic::linux::tmux::cmd::source-file      # source-file: (re)load a config file into the running server; bind it to a key to apply .tmux.conf edits without restart
topic::linux::tmux::cmd::show-messages    # show-messages (Prefix ~): view the server message log; useful for debugging bindings and hooks
```

---

### Scripting and Automation

```
topic::linux::tmux::script::detached-setup # scripted setup: tmux new-session -d then a series of split-window/send-keys builds a full workspace non-interactively
topic::linux::tmux::script::send-keys     # send-keys pattern: send-keys -t target 'command' Enter runs a command in a specific pane from a script
topic::linux::tmux::script::layout-script # project layout script: a shell script that creates named windows/panes and starts servers/logs/editor; poor-man's tmuxinator
topic::linux::tmux::script::tmuxinator    # tmuxinator / tmuxp: YAML-defined project layouts; declare windows, panes, and commands; reproducible dev environments
topic::linux::tmux::script::has-session   # has-session (-t name): exit status tells whether a session exists; guard scripts to attach-or-create idempotently
topic::linux::tmux::script::control-mode  # control mode (-CC): machine-readable protocol for programs (e.g. iTerm2 tmux integration) to drive tmux as a backend
topic::linux::tmux::script::hooks         # hooks: set-hook runs commands on events (session-created, pane-exited, client-attached); automate reactions to lifecycle events
topic::linux::tmux::script::wait-for      # wait-for: signal/lock primitive to synchronize shell and tmux in scripts; block until another command signals a channel
```

---

### Configuration

```
topic::linux::tmux::config::file          # ~/.tmux.conf: read once when the server starts; a sequence of tmux commands (set-option, bind-key, source-file)
topic::linux::tmux::config::xdg           # XDG location: tmux 3.1+ also reads $XDG_CONFIG_HOME/tmux/tmux.conf; keep config under ~/.config/tmux
topic::linux::tmux::config::reload        # reload: config is not re-read automatically; bind r to source-file ~/.tmux.conf and show a "reloaded" message
topic::linux::tmux::config::set-syntax    # set-option syntax: set -g (global), set -s (server), setw / set -w (window); -g is the most common for user config
topic::linux::tmux::config::prefix-remap  # prefix remap idiom: set -g prefix C-a; unbind C-b; bind C-a send-prefix — the canonical opening lines of many configs
topic::linux::tmux::config::mouse         # mouse: set -g mouse on (tmux 2.1+) enables click-to-select pane, drag-to-resize, scroll-to-copy-mode in one option
topic::linux::tmux::config::base-index    # base-index / pane-base-index: start window and pane numbering at 1 to match keyboard layout (set -g base-index 1)
topic::linux::tmux::config::vi-mode       # setw -g mode-keys vi and status-keys vi: use vi bindings in copy mode and the command prompt
topic::linux::tmux::config::escape-time   # set -sg escape-time 0: remove the delay tmux waits after Escape; fixes laggy Esc in Vim inside tmux
topic::linux::tmux::config::term-256color # set -g default-terminal "tmux-256color" (or screen-256color): correct TERM and color support; add RGB via terminal-overrides
topic::linux::tmux::config::truecolor     # true color: terminal-overrides ",*:Tc" (or set-option -sa terminal-features) enables 24-bit color passthrough for editors
```

---

### Options and Settings

```
topic::linux::tmux::options::scopes       # option scopes: server (-s), session/global (-g), window (-w), and pane options; more specific scopes override broader ones
topic::linux::tmux::options::show         # show-options (show -g) / show-window-options: inspect current option values for debugging config
topic::linux::tmux::options::status-interval # status-interval: how often (seconds) the status line refreshes; lower for live clocks, higher to save resources
topic::linux::tmux::options::renumber     # renumber-windows / automatic-rename / allow-rename: window-naming behavior toggles commonly set in config
topic::linux::tmux::options::destroy-unattached # destroy-unattached / detach-on-destroy: control whether sessions/clients survive when the last window or session goes away
topic::linux::tmux::options::aggressive-resize # aggressive-resize: resize a window to the smallest attached client viewing it, not the whole session; helps multi-client
topic::linux::tmux::options::focus-events # focus-events on: forward terminal focus in/out events to programs (Vim autoread, etc.) running inside panes
topic::linux::tmux::options::set-titles   # set-titles / set-titles-string: update the outer terminal emulator's title bar from tmux using format strings
```

---

### Status Line

```
topic::linux::tmux::status::concept       # status line: the bar (default bottom) showing session name, window list, and left/right widgets; fully customizable
topic::linux::tmux::status::position      # status-position top|bottom and status on|off|2 (multi-row): where and whether the status bar appears
topic::linux::tmux::status::left-right    # status-left / status-right: format strings for the corners; commonly session name on the left, clock/host/load on the right
topic::linux::tmux::status::window-format # window-status-format / window-status-current-format: how each window entry renders; highlight the active window
topic::linux::tmux::status::formats       # format interpolation: #S session, #I window index, #W window name, #P pane, #H host — expanded inside status strings
topic::linux::tmux::status::shell-interp  # shell in status: #(command) runs a shell command and inserts its output; refreshed on status-interval (e.g. battery, git branch)
topic::linux::tmux::status::colors        # styling: status-style, window-status-current-style, and #[fg=…,bg=…,bold] inline style directives set colors and attributes
topic::linux::tmux::status::justify       # status-justify left|center|right: alignment of the window list within the status bar
```

---

### Targets and Format Strings

```
topic::linux::tmux::target::syntax        # target syntax: -t session:window.pane addresses a specific object; parts are optional and default to "current"
topic::linux::tmux::target::session       # session target: -t name or -t $id; = for exact name match; used by attach, switch-client, kill-session
topic::linux::tmux::target::window        # window target: session:index or :name; special tokens {start} {end} {last} + - . target relative windows
topic::linux::tmux::target::pane          # pane target: window.pane-index or %id; tokens {left}{right}{up}{down}{last}{next} target panes by position
topic::linux::tmux::target::special-tokens # special tokens: {last}, {next}, {previous}, {top}, {bottom}, and unique %pane / @window / $session IDs (stable across renames)
topic::linux::tmux::format::concept       # format strings: #{...} expansions (e.g. #{pane_current_path}, #{window_name}) power status, titles, choose-tree, and scripts
topic::linux::tmux::format::conditionals  # format conditionals: #{?condition,true-part,false-part} branch inside a format; e.g. show a marker only when zoomed
topic::linux::tmux::format::filters       # format modifiers: #{=/10:...} truncate, #{b:...} basename, #{t:...} time; transform values inside format strings
```

---

### Plugins and Ecosystem

```
topic::linux::tmux::plugins::tpm          # TPM (Tmux Plugin Manager): declare plugins in .tmux.conf with set -g @plugin; Prefix I installs, Prefix U updates
topic::linux::tmux::plugins::resurrect    # tmux-resurrect: save and restore sessions, windows, panes, and running programs across a reboot or server restart
topic::linux::tmux::plugins::continuum    # tmux-continuum: automatic periodic saves + restore on start; builds on resurrect for hands-off persistence
topic::linux::tmux::plugins::sensible     # tmux-sensible: a set of widely-agreed default options (escape-time, history-limit, reload binding) as a baseline
topic::linux::tmux::plugins::yank         # tmux-yank: streamlined copy-to-system-clipboard across macOS/Linux/Wayland; wraps copy-pipe with the right tool
topic::linux::tmux::plugins::theme        # theme/status plugins: catppuccin, powerline, dracula — prebuilt status-line styling installed via TPM
topic::linux::tmux::plugins::navigator    # vim-tmux-navigator: unify C-h/j/k/l to move seamlessly between Vim splits and tmux panes; a very common pairing
```

---

### Real-World Patterns

```
topic::linux::tmux::patterns::ssh-persistence # SSH persistence: run tmux on the remote host so long jobs and shells survive dropped connections; reattach after reconnect
topic::linux::tmux::patterns::dev-workspace # dev workspace: one window for editor, one for a dev server, one for logs; scripted so the whole layout starts with one command
topic::linux::tmux::patterns::pair-programming # pair programming: two clients attach to the same session (shared socket) and see the same panes in real time
topic::linux::tmux::patterns::log-tailing # log tailing: a dedicated pane running tail -f or journalctl -f alongside the editor for live feedback
topic::linux::tmux::patterns::sync-fleet  # fleet operations: synchronize-panes to run the same command across several SSH panes (e.g. a cluster) simultaneously
topic::linux::tmux::patterns::long-running # long-running jobs: start a build/migration in a detached session so it survives logout; reattach to check progress
topic::linux::tmux::patterns::nested-remote # nested local+remote: local tmux plus tmux on the server; use a distinct inner prefix or send-prefix to avoid key conflicts
topic::linux::tmux::patterns::popup       # display-popup (tmux 3.2+): floating overlay window for a quick shell, notes, or a scratch command without disturbing layout
```

---

## Pipeline Composition

```
topic::linux::xargs::model                # build argv from stdin: cmd1 | xargs cmd2 — turns a stream of names into command arguments
topic::linux::xargs::null-safe            # find -print0 | xargs -0 — the ONLY safe form for arbitrary filenames (spaces/newlines)
topic::linux::xargs::placement            # -I {} — place arg mid-command (one invocation per item); mv-into-dir, curl per-URL
topic::linux::xargs::batching             # -n 100 max args per invocation; default packs up to ARG_MAX; -r don't run on empty input (GNU)
topic::linux::xargs::parallel             # -P 8 — run up to 8 invocations concurrently; poor man's parallel: xargs -P$(nproc) -n1
topic::linux::xargs::gotchas              # quotes/backslashes mangled without -0; -I implies -n1 (slow); echo by default if no command given
topic::linux::parallel::usage             # GNU parallel — job engine: parallel gzip ::: *.log; reads stdin like xargs; -j jobs, -k keep order
topic::linux::parallel::placeholders      # {} input, {.} strip extension, {/} basename, {//} dirname, {#} job number — richer than xargs -I
topic::linux::parallel::control           # --dry-run print commands, --halt now,fail=1, --joblog log, --retries N, --bar progress
topic::linux::parallel::remote            # -S server1,server2 — distribute jobs over SSH; --transferfile/--return for data movement
topic::linux::parallel::vs-xargs          # parallel: per-job placeholders, remote, job control, output serialization; xargs: POSIX, always installed
```

---

## Networking Tools

`curl` has its own full section below, as do [ssh-keygen](#ssh-keygen) and
[OpenSSL](#openssl).

```
topic::linux::wget::usage                 # wget URL — download-first tool: resumable -c, retries by default, -q quiet, -O output (- for stdout)
topic::linux::wget::mirror                # wget -r -np -k — recursive site mirror (no-parent, convert links); --level depth; polite with --wait
topic::linux::wget::vs-curl               # wget = downloads/mirroring, recursion; curl = protocols, APIs, fine control, libcurl; sysadmin keeps both
topic::linux::ssh::basics                 # ssh user@host -p 2222 'command' — remote shell or one-shot command; -v/-vvv debug handshake
topic::linux::ssh::config                 # ~/.ssh/config: Host alias → HostName, User, Port, IdentityFile, ProxyJump; per-host beats CLI flags every day
topic::linux::ssh::keys-agent             # key auth: ssh-keygen (full subtree below), ssh-copy-id user@host; ssh-agent + ssh-add caches passphrases
topic::linux::ssh::tunnel                 # leaves: ::tunnel::local (-L 8080:db:5432 reach remote-side service), ::tunnel::remote (-R expose local), ::tunnel::socks (-D 1080 dynamic proxy), ::tunnel::flags (-N -f background, no shell)
topic::linux::ssh::jump                   # -J bastion (ProxyJump) — hop through bastion hosts; chains allowed; replaces ProxyCommand+nc
topic::linux::ssh::known-hosts            # ~/.ssh/known_hosts TOFU model; host key changed = MITM warning; ssh-keygen -R host to clear a stale key
topic::linux::ssh::escape                 # ~. kill hung session, ~C command line, ~# list forwards — escape sequences after newline
topic::linux::ssh::keepalive              # ServerAliveInterval 60 / ServerAliveCountMax — survive NAT idle timeouts; sshd side: ClientAlive*
topic::linux::ssh::multiplex              # ControlMaster auto + ControlPath + ControlPersist — reuse one TCP/auth for many sessions; fast repeated ssh/scp
topic::linux::scp::usage                  # scp file user@host:/path (and reverse, or host1:f host2:f -3); -r dirs, -P port (capital!), -p preserve times
topic::linux::scp::status                 # modern OpenSSH scp rides the SFTP protocol; for trees/resume/sync prefer rsync or sftp
topic::linux::rsync::delta                # rsync copies only changed blocks/files — resumable, restartable; THE sync/backup workhorse
topic::linux::rsync::archive              # -a = -rlptgoD (recursive + preserve links/perms/times/group/owner/devices); add -H hardlinks, -A ACLs, -X xattrs
topic::linux::rsync::trailing-slash       # src/ = contents of src; src = the dir itself — the most consequential character in rsync
topic::linux::rsync::delete-dry-run       # --delete makes dst mirror src (removes extras) — ALWAYS rehearse with -n (dry run) + -v first
topic::linux::rsync::flag                 # leaves: ::flag::compress (-z), ::flag::progress (-P = --partial --progress), ::flag::exclude (--exclude pattern / --exclude-from), ::flag::ssh (-e 'ssh -p 2222')
topic::linux::rsync::recipe               # leaves: ::recipe::backup (-aHAX --delete src/ dst/), ::recipe::remote-pull (user@host:src/ dst/), ::recipe::move-verify (--checksum), ::recipe::bwlimit
topic::linux::dig::usage                  # dig example.com — full DNS answer; +short just the data; @8.8.8.8 ask a specific server
topic::linux::dig::record-types           # dig MX/TXT/NS/AAAA/CNAME name; dig -x IP reverse PTR; ANY mostly dead on public resolvers
topic::linux::dig::trace                  # dig +trace name — walk root → TLD → authoritative; debug delegation and propagation
topic::linux::dig::reading                # ANSWER section, TTL countdown, AA flag (authoritative), status NOERROR/NXDOMAIN/SERVFAIL — each means a different failure
topic::linux::host::usage                 # host name — terse lookup (A/AAAA/MX in one shot); host IP reverse; quick sanity check, dig for detail
topic::linux::nslookup::usage             # nslookup name [server] — older DNS query tool, one-shot or interactive; still the default on Windows; prefer dig on Linux
topic::linux::ping::usage                 # ping -c4 host — reachability + RTT; -i interval, -W timeout, -s size; ping6/-6 for IPv6
topic::linux::ping::interpret             # loss% and rtt min/avg/max/mdev; TTL hints at hop count/OS; no reply ≠ host down (ICMP often filtered)
topic::linux::ping::pmtu                  # ping -M do -s 1472 host — don't-fragment probe to find path MTU issues (VPN/jumbo mysteries)
topic::linux::traceroute::mechanics       # increments TTL, each hop returns ICMP time-exceeded — maps the path; * = filtered/ratelimited hop
topic::linux::traceroute::modes           # default UDP; -I ICMP, -T TCP (traces like real traffic through firewalls); tracepath = no-root MTU-aware cousin
topic::linux::mtr::usage                  # mtr host — live traceroute+ping per hop; -r -c100 report mode for tickets
topic::linux::mtr::interpret              # loss at intermediate hop but not at destination = router deprioritizing ICMP, NOT path loss — read the last hop
topic::linux::ss::listening               # ss -tulpn — TCP+UDP listeners with PIDs; THE "what is on this port" command (replaces netstat)
topic::linux::ss::filters                 # ss -t state established '( dport = :443 )' — state and address/port filter language
topic::linux::ss::stats                   # ss -s socket summary; ss -tin per-connection TCP internals (rtt, cwnd, retrans) — network perf triage
topic::linux::ss::usage                   # ss — socket statistics, replaces netstat; default lists established sockets; -t TCP, -u UDP, -x Unix, -a all, -l listening, -p process
topic::linux::nc::client                  # nc host port — raw TCP talk; -z port probe (nc -zv host 22), -u UDP, -w timeout; banner grabbing
topic::linux::nc::listen                  # nc -l -p 8080 — ad-hoc listener: test firewalls, receive a file (nc -l > f; nc host port < f), debug clients
topic::linux::nc::variants                # openbsd-nc vs traditional (-e exec) vs ncat (nmap, TLS + access control); flags differ — check which nc you have
topic::linux::tcpdump::capture            # tcpdump -i eth0 -nn — sniff (no DNS/port resolution); -c 100 stop after count; needs root/CAP_NET_RAW
topic::linux::tcpdump::bpf                # filters: host 10.0.0.5 and port 443, not port 22, tcp[tcpflags] & tcp-syn != 0 — cut noise at capture time
topic::linux::tcpdump::files              # -w cap.pcap write, -r read back, -s0 full packets — capture on server, analyze in Wireshark locally
topic::linux::tcpdump::payload            # -A ASCII / -X hex+ASCII payload view — read plaintext protocols (HTTP, SMTP) on the wire
```

---

## curl

The full curl CLI surface: request construction, methods, headers,
bodies, auth, TLS/mTLS, redirects, cookies, proxies, transfers,
connection tuning, parallelism, config files, scripting patterns, and
debugging. Targets curl 8.x.

### Core Concepts

```
topic::linux::curl::concepts::what        # curl: command-line tool and library for transferring data with URLs; supports 25+ protocols
topic::linux::curl::concepts::protocols   # supported protocols: HTTP/1.1, HTTP/2, HTTP/3, HTTPS, FTP, FTPS, SFTP, SCP, SMTP, IMAP, WebSocket, and more
topic::linux::curl::concepts::http2       # HTTP/2: --http2 flag; multiplexing, header compression, binary framing
topic::linux::curl::concepts::http3       # HTTP/3: --http3 flag; QUIC transport; requires curl built with HTTP/3 support
topic::linux::curl::concepts::exit-codes  # exit codes: 0 success, 6 DNS failure, 7 connection refused, 22 HTTP error (with -f), 28 timeout, 35 TLS error
topic::linux::curl::concepts::url-syntax  # URL syntax: scheme://[user:pass@]host[:port]/path[?query][#fragment]
topic::linux::curl::concepts::url-globbing # URL globbing: {a,b,c} alternatives, [1-5] ranges — generate multiple URLs in one command
topic::linux::curl::concepts::vs-wget     # curl vs wget: curl = transfer tool (stdout); wget = downloader (recursive, retry); curl broader protocol support
topic::linux::curl::concepts::vs-httpie   # curl vs HTTPie: HTTPie = human-friendly defaults, JSON auto-detect; curl = universal, scriptable, always available
```

---

### Basic Request Construction

```
topic::linux::curl::basic::url-positional # URL as positional arg: curl https://example.com — no flag needed
topic::linux::curl::basic::multiple-urls  # multiple URLs: curl url1 url2 — sequential requests in one invocation
topic::linux::curl::basic::silent         # -s / --silent: suppress progress meter and error messages; essential in scripts
topic::linux::curl::basic::silent-with-errors # -sS: suppress progress but still show errors (--silent --show-error combined)
topic::linux::curl::basic::include-headers # -i / --include: include response headers in stdout output
topic::linux::curl::basic::head-only      # -I / --head: send HEAD request; print response headers only
topic::linux::curl::basic::output-to-file # -o file / --output file: write response body to named file
topic::linux::curl::basic::remote-name    # -O / --remote-name: save response to file named after the URL's last path segment
topic::linux::curl::basic::location       # -L / --location: follow HTTP redirects (301, 302, 307, 308) automatically
topic::linux::curl::basic::max-time       # -m N / --max-time N: total operation time limit in seconds; kills hung transfers
topic::linux::curl::basic::connect-timeout # --connect-timeout N: time limit for establishing the TCP connection only
topic::linux::curl::basic::verbose        # -v / --verbose: show request/response headers + TLS handshake details on stderr
```

---

### HTTP Methods

```
topic::linux::curl::method::get           # GET (default): curl https://api.example.com/users — no flag needed
topic::linux::curl::method::post          # -X POST or -d "body" (implies POST): create a resource
topic::linux::curl::method::put           # -X PUT -d "body": full replacement of a resource
topic::linux::curl::method::patch         # -X PATCH -d "body": partial update of a resource
topic::linux::curl::method::delete        # -X DELETE: remove a resource
topic::linux::curl::method::head          # -I / --head: HEAD request — headers only, no body
topic::linux::curl::method::options       # -X OPTIONS: retrieve supported methods; used in CORS preflight inspection
topic::linux::curl::method::custom        # -X METHOD: any arbitrary HTTP method string
topic::linux::curl::method::x-vs-data     # -X POST alone sends no body; -d implies POST and sets Content-Type; prefer -d over -X POST
```

---

### Request Headers

```
topic::linux::curl::headers::set          # -H "Name: Value" / --header "Name: Value": add or override a request header
topic::linux::curl::headers::multiple     # multiple -H flags: each -H adds one header; use repeatedly for multiple headers
topic::linux::curl::headers::content-type # -H "Content-Type: application/json": always set explicitly when sending a body
topic::linux::curl::headers::accept       # -H "Accept: application/json": tell server which response format is preferred
topic::linux::curl::headers::authorization # -H "Authorization: Bearer TOKEN": standard auth header pattern
topic::linux::curl::headers::remove       # -H "Header-Name:": empty value after colon removes a default header from the request
topic::linux::curl::headers::host         # -H "Host: other.example.com": override Host header — useful for vhost testing
topic::linux::curl::headers::user-agent   # -A "string" / --user-agent "string": override the User-Agent header (default: curl/version)
topic::linux::curl::headers::referer      # -e "URL" / --referer "URL": set the Referer header
topic::linux::curl::headers::custom-default # curl default headers: Host, User-Agent, Accept: */*; all can be overridden with -H
```

---

### Request Body

```
topic::linux::curl::body::data-string     # -d "string" / --data "string": send URL-encoded body; implies POST; Content-Type: application/x-www-form-urlencoded
topic::linux::curl::body::data-json       # -d '{"key":"value"}' -H "Content-Type: application/json": send JSON body
topic::linux::curl::body::data-from-file  # -d @filename: read body from file; @ prefix = file reference
topic::linux::curl::body::data-from-stdin # -d @-: read body from stdin — enables piping: echo '{}' | curl -d @- URL
topic::linux::curl::body::data-urlencode  # --data-urlencode "param=value with spaces": URL-encodes the value; good for form params
topic::linux::curl::body::data-raw        # --data-raw "string": like -d but @ is not treated as filename
topic::linux::curl::body::data-binary     # --data-binary @file: send binary file contents exactly; no newline stripping
topic::linux::curl::body::form            # -F "field=value" / --form: multipart/form-data; for file upload forms
topic::linux::curl::body::form-file       # -F "file=@/path/to/file": multipart file upload; adds filename and MIME type
topic::linux::curl::body::form-type       # -F "file=@path;type=image/png": explicit MIME type on form field
topic::linux::curl::body::json-flag       # --json "body": shorthand for -d + Content-Type: application/json + Accept: application/json (curl 7.82+)
topic::linux::curl::body::compressed      # --compressed: send Accept-Encoding: gzip; automatically decompress gzip/deflate response
```

---

### Response Inspection

```
topic::linux::curl::response::headers-only # -I: HEAD request for headers; -i: include headers above body in GET response
topic::linux::curl::response::write-out   # -w "format" / --write-out: print metadata after transfer using format variables
topic::linux::curl::response::write-out-code # -w "%{http_code}": print HTTP status code after transfer — common in scripts
topic::linux::curl::response::write-out-vars # write-out variables: %{http_code}, %{time_total}, %{size_download}, %{url_effective}, %{content_type}, %{redirect_url}
topic::linux::curl::response::write-out-json # -w "%{json}": output all write-out variables as a JSON object (curl 7.70+)
topic::linux::curl::response::fail-on-error # -f / --fail: exit with code 22 on HTTP 4xx/5xx — makes curl usable in scripts with set -e
topic::linux::curl::response::fail-with-body # --fail-with-body: like -f but still outputs response body on error (curl 7.76+)
topic::linux::curl::response::dump-header # -D file / --dump-header file: save response headers to a separate file
topic::linux::curl::response::stderr      # --stderr file: redirect stderr (verbose output) to a file instead of terminal
topic::linux::curl::response::head-from-body # -i output order: status line, headers, blank line, body — all in stdout when -i used
```

---

### Authentication

```
topic::linux::curl::auth::basic           # -u user:pass / --user user:pass: HTTP Basic auth; base64-encodes credentials in Authorization header
topic::linux::curl::auth::basic-prompt    # -u user: omit password to have curl prompt securely (no password in shell history)
topic::linux::curl::auth::bearer          # -H "Authorization: Bearer TOKEN": OAuth2 / JWT bearer token auth
topic::linux::curl::auth::digest          # --digest -u user:pass: HTTP Digest auth; challenge-response, avoids sending password in clear
topic::linux::curl::auth::ntlm            # --ntlm -u user:pass: NTLM auth for Windows/Active Directory endpoints
topic::linux::curl::auth::negotiate       # --negotiate -u :: Kerberos/SPNEGO negotiation auth; -u :: required (empty credentials)
topic::linux::curl::auth::aws-sigv4       # --aws-sigv4 "aws:amz:REGION:SERVICE": AWS Signature Version 4; requires -u "AKID:SECRET"
topic::linux::curl::auth::anyauth         # --anyauth: let curl pick the most secure available auth method from server challenge
topic::linux::curl::auth::netrc           # --netrc / -n: read credentials from ~/.netrc; machine/login/password entries
topic::linux::curl::auth::netrc-file      # --netrc-file /path: specify alternate netrc file location
topic::linux::curl::auth::oauth2-bearer   # --oauth2-bearer TOKEN: set OAuth2 bearer token (IMAP/SMTP/POP3 support too)
```

---

### TLS and Certificates

```
topic::linux::curl::tls::default          # HTTPS by default: curl validates server cert against system CA bundle
topic::linux::curl::tls::insecure         # -k / --insecure: skip TLS certificate verification — NEVER use in production scripts
topic::linux::curl::tls::cacert           # --cacert /path/to/ca.pem: trust a specific CA certificate (self-signed, internal CA)
topic::linux::curl::tls::capath           # --capath /dir: directory of CA certs (hashed); alternative to single --cacert file
topic::linux::curl::tls::cert             # --cert /path/to/cert.pem: client certificate for mTLS (mutual TLS)
topic::linux::curl::tls::key              # --key /path/to/key.pem: private key for client cert; paired with --cert
topic::linux::curl::tls::cert-and-key-combined # --cert cert.pem:password: key embedded in cert file with optional passphrase
topic::linux::curl::tls::key-type         # --key-type PEM|DER|ENG: format of the private key file
topic::linux::curl::tls::cert-type        # --cert-type PEM|DER|P12: format of the client certificate
topic::linux::curl::tls::p12              # --cert file.p12 --cert-type P12: PKCS#12 bundle for client cert + key
topic::linux::curl::tls::pinnedpubkey     # --pinnedpubkey "sha256//hash": pin a specific public key; reject any other cert
topic::linux::curl::tls::version          # --tlsv1.2 / --tlsv1.3 / --tls-max 1.3: force minimum or exact TLS version
topic::linux::curl::tls::ciphers          # --ciphers LIST: restrict allowed TLS cipher suites
topic::linux::curl::tls::alpn             # --no-alpn: disable ALPN; --alpn: re-enable; controls HTTP/2 negotiation
topic::linux::curl::tls::resolve          # --resolve host:port:addr: override DNS for a specific host — test with specific IP without DNS
topic::linux::curl::tls::doh              # --doh-url URL: use DNS-over-HTTPS for name resolution (curl 7.62+)
topic::linux::curl::tls::hsts             # --hsts file: maintain HSTS list; honor Strict-Transport-Security (curl 7.74+)
```

---

### Redirects

```
topic::linux::curl::redirect::follow      # -L / --location: follow 3xx redirects; curl does NOT follow by default
topic::linux::curl::redirect::max         # --max-redirs N: maximum number of redirects to follow (default 30); -1 = infinite
topic::linux::curl::redirect::post-follow # --post301 / --post302 / --post303: preserve POST method after redirect (default downgrades to GET)
topic::linux::curl::redirect::url-effective # -w "%{url_effective}": print the final URL after all redirects
topic::linux::curl::redirect::proto-redir # --proto-redir PROTOCOLS: allow redirects only to listed protocols (e.g., https)
```

---

### Cookies

```
topic::linux::curl::cookies::send         # -b "name=value" / --cookie "name=value": send cookies with request
topic::linux::curl::cookies::send-file    # -b cookiefile: read cookies from file in Netscape format
topic::linux::curl::cookies::save         # -c cookiefile / --cookie-jar cookiefile: save received cookies to file
topic::linux::curl::cookies::session      # cookie session: -b and -c on same file — read existing, write new; simulates browser session
topic::linux::curl::cookies::list         # -b cookiefile -c /dev/null -v: view cookies being sent (in verbose output)
topic::linux::curl::cookies::netscape-format # Netscape cookie format: tab-separated fields — domain, flag, path, secure, expiry, name, value
```

---

### Proxy

```
topic::linux::curl::proxy::http           # -x http://host:port / --proxy: route traffic through HTTP/HTTPS proxy
topic::linux::curl::proxy::socks5         # --socks5 host:port: route through SOCKS5 proxy; DNS resolved by proxy
topic::linux::curl::proxy::socks5-hostname # --socks5-hostname host:port: SOCKS5 with DNS resolved remotely (prevents DNS leak)
topic::linux::curl::proxy::env            # respects http_proxy, https_proxy, no_proxy env vars automatically
topic::linux::curl::proxy::noproxy        # --noproxy "host1,host2,.example.com": bypass proxy for listed hosts/domains
topic::linux::curl::proxy::auth           # -U user:pass / --proxy-user: credentials for authenticated proxy
topic::linux::curl::proxy::tunnel         # --proxytunnel: HTTP CONNECT tunnel through proxy for non-HTTP protocols
topic::linux::curl::proxy::preproxy       # --preproxy socks5://host: first proxy hop before --proxy (double-hop)
```

---

### File Transfer — Download

```
topic::linux::curl::download::output-file # -o filename: save to specific filename
topic::linux::curl::download::remote-name # -O: save with server-side filename from URL last segment
topic::linux::curl::download::multiple-O  # multiple -O: one per URL in a multi-URL invocation
topic::linux::curl::download::continue    # -C - / --continue-at -: resume interrupted download from where it stopped
topic::linux::curl::download::continue-offset # -C OFFSET: resume from explicit byte offset
topic::linux::curl::download::range       # -r "0-1023" / --range "0-1023": request specific byte range (HTTP Range header)
topic::linux::curl::download::speed-limit # --limit-rate 1M: limit download speed (bytes/s, k=KB, M=MB) — avoids bandwidth saturation
topic::linux::curl::download::retry       # --retry N: retry on transient errors; default 0; use with --retry-delay and --retry-max-time
topic::linux::curl::download::retry-delay # --retry-delay N: wait N seconds between retries
topic::linux::curl::download::retry-max-time # --retry-max-time N: total time budget for all retries in seconds
topic::linux::curl::download::retry-connrefused # --retry-connrefused: also retry on connection refused (useful for service startup waits)
topic::linux::curl::download::progress    # --progress-bar / -#: show a simple progress bar instead of detailed stats
topic::linux::curl::download::no-progress # -s / --silent: suppress all progress output — use in scripts
topic::linux::curl::download::parallel    # --parallel / -Z: download multiple URLs in parallel (curl 7.66+)
```

---

### File Transfer — Upload

```
topic::linux::curl::upload::put           # -T file / --upload-file file: PUT file to URL; Content-Length set automatically
topic::linux::curl::upload::put-stdin     # -T -: read upload data from stdin; pipe content to curl
topic::linux::curl::upload::form-multipart # -F "file=@path": multipart/form-data file upload (HTML form equivalent)
topic::linux::curl::upload::ftp-upload    # curl ftp://host/path -T file -u user:pass: FTP file upload
topic::linux::curl::upload::sftp-upload   # curl sftp://host/path -T file --key id_rsa: SFTP upload with key auth
topic::linux::curl::upload::append        # --ftp-append: append to existing file instead of overwriting (FTP/SFTP)
topic::linux::curl::upload::speed-limit   # --limit-rate 500k: throttle upload bandwidth — polite uploads to shared services
```

---

### Connection and Timeout Tuning

```
topic::linux::curl::conn::connect-timeout # --connect-timeout N: seconds to wait for TCP connection; default: none
topic::linux::curl::conn::max-time        # -m N / --max-time N: total time limit for entire operation; kills stalled transfers
topic::linux::curl::conn::keepalive       # --keepalive-time N: interval for TCP keepalive probes; default 60s
topic::linux::curl::conn::no-keepalive    # --no-keepalive: disable TCP keepalive
topic::linux::curl::conn::interface       # --interface eth0: bind to specific network interface or local IP
topic::linux::curl::conn::local-port      # --local-port 8000-8999: bind to specific local port range
topic::linux::curl::conn::ipv4            # -4 / --ipv4: force IPv4 address resolution only
topic::linux::curl::conn::ipv6            # -6 / --ipv6: force IPv6 address resolution only
topic::linux::curl::conn::resolve         # --resolve host:port:addr: pre-populate DNS cache; bypass DNS for specific host
topic::linux::curl::conn::haproxy-protocol # --haproxy-protocol: send HAProxy PROXY protocol v1 header on connection
topic::linux::curl::conn::speed-limit-dl  # --limit-rate N: cap transfer rate for download or upload (k, M suffixes)
topic::linux::curl::conn::expect100       # --expect100-timeout N: seconds to wait for 100-Continue before sending body
topic::linux::curl::conn::no-buffer       # -N / --no-buffer: disable output buffering; stream data as received
```

---

### Parallel and Repeated Requests

```
topic::linux::curl::parallel::flag        # -Z / --parallel: fetch all listed URLs in parallel (curl 7.66+)
topic::linux::curl::parallel::max         # --parallel-max N: maximum concurrent connections in parallel mode (default 50)
topic::linux::curl::parallel::immediate   # --parallel-immediate: don't wait for slow connections before starting next (curl 7.68+)
topic::linux::curl::parallel::url-glob    # URL glob {1..100}: curl generates N URLs; combine with -o "file_#1.html"
topic::linux::curl::parallel::xargs       # xargs -P N: parallelize multiple curl invocations via shell (classic approach pre-Z)
topic::linux::curl::parallel::loop-shell  # for loop + &: background curl calls; wait at end — simple parallel without xargs
```

---

### Unix Sockets and Alternative Transports

```
topic::linux::curl::transport::unix-socket # --unix-socket /path/to/socket: connect via Unix domain socket instead of TCP
topic::linux::curl::transport::unix-socket-use # use case: curl --unix-socket /var/run/docker.sock http://localhost/containers/json
topic::linux::curl::transport::abstract-socket # --abstract-unix-socket name: Linux abstract namespace socket (no filesystem path)
topic::linux::curl::transport::tcp-nodelay # --tcp-nodelay: disable Nagle algorithm; lower latency for small payloads
topic::linux::curl::transport::tcp-fastopen # --tcp-fastopen: enable TCP Fast Open; reduces round trips on first connection
topic::linux::curl::transport::http2-prior-knowledge # --http2-prior-knowledge: skip HTTP upgrade; assume server speaks HTTP/2 immediately
```

---

### Output and Formatting

```
topic::linux::curl::output::write-out     # -w "FORMAT": print metadata after transfer; see write-out variables
topic::linux::curl::output::write-out-newline # -w "\n": add trailing newline after body; avoids prompt appearing on same line
topic::linux::curl::output::write-out-json # -w "%{json}": full JSON object of all write-out fields (curl 7.70+)
topic::linux::curl::output::silent        # -s: suppress progress and errors
topic::linux::curl::output::show-error    # -S / --show-error: re-enable error messages when -s is active
topic::linux::curl::output::trace         # --trace file: full hex dump of all sent/received data to file
topic::linux::curl::output::trace-ascii   # --trace-ascii file: ASCII-only trace dump; easier to read for text protocols
topic::linux::curl::output::trace-time    # --trace-time: prepend timestamp to each trace line
topic::linux::curl::output::stderr-file   # --stderr file: redirect stderr output to a file
topic::linux::curl::output::jq-pipe       # curl ... | jq '.field': pipe JSON response to jq for extraction/filtering
topic::linux::curl::output::color         # --color / --no-color: control ANSI color in output (curl 8.3+)
topic::linux::curl::output::head-response # -i: include HTTP response headers before body in stdout stream
```

---

### Config and Reuse

```
topic::linux::curl::config::curlrc        # ~/.curlrc: default config file; flags applied to every curl invocation
topic::linux::curl::config::curlrc-format # curlrc format: one flag per line, no leading dashes; e.g. silent or header = "Accept: application/json"
topic::linux::curl::config::config-flag   # -K file / --config file: read flags from specified config file
topic::linux::curl::config::disable-curlrc # -q / --disable: prevent loading ~/.curlrc — useful in scripts for reproducibility
topic::linux::curl::config::env-vars      # environment variables: CURL_CA_BUNDLE, CURL_SSL_BACKEND, http_proxy, HTTPS_PROXY, NO_PROXY
topic::linux::curl::config::netrc         # --netrc / -n: read credentials from ~/.netrc; machine/login/password triples
topic::linux::curl::config::url-file      # --url-query / --url: URL construction flags; --url-file to read URLs from file (curl 7.84+)
```

---

### Scripting Patterns

```
topic::linux::curl::scripting::check-status # capture status: HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" URL)
topic::linux::curl::scripting::fail-fast  # -f / --fail: exit non-zero on 4xx/5xx; combine with set -e for fail-fast scripts
topic::linux::curl::scripting::fail-with-body # --fail-with-body: fail exit code but still capture error body for logging (curl 7.76+)
topic::linux::curl::scripting::output-capture # BODY=$(curl -s URL): capture response body in shell variable
topic::linux::curl::scripting::headers-separate # separate headers and body: -D headers.txt -o body.txt URL
topic::linux::curl::scripting::heredoc-json # JSON body from heredoc: curl -d @- URL <<'EOF' ... EOF — avoids quoting issues
topic::linux::curl::scripting::env-var-token # token from env: -H "Authorization: Bearer $API_TOKEN" — never hardcode tokens
topic::linux::curl::scripting::retry-loop # retry loop: until curl -sf URL; do sleep 5; done — wait for service readiness
topic::linux::curl::scripting::retry-builtin # --retry N --retry-delay 5 --retry-connrefused: built-in retry without shell loop
topic::linux::curl::scripting::parallel-urls # parallel with -Z: curl -Z -o "out_#1.json" https://api/items/{1..50}
topic::linux::curl::scripting::jq-extract # extract field: curl -s URL | jq -r '.access_token' — get token from JSON response
topic::linux::curl::scripting::pipe-to-file # tee for dual output: curl -s URL | tee response.json | jq .
topic::linux::curl::scripting::no-history # avoid credentials in history: read -rs PASS; curl -u "user:$PASS" — prompt for password
topic::linux::curl::scripting::xargs-parallel # classic parallel: cat urls.txt | xargs -P 10 -I{} curl -s -o /dev/null {}
```

---

### Debugging and Tracing

```
topic::linux::curl::debug::verbose        # -v: show request/response headers and TLS handshake on stderr; most useful first step
topic::linux::curl::debug::verbose2       # --verbose output anatomy: > = sent, < = received, * = info (TLS, connection, redirect)
topic::linux::curl::debug::trace          # --trace file: full byte-level hex+ASCII dump of everything sent and received
topic::linux::curl::debug::trace-ascii    # --trace-ascii file: ASCII dump only; readable for text protocols (HTTP, SMTP)
topic::linux::curl::debug::trace-time     # --trace-time: prefix every trace line with timestamp — trace timing issues
topic::linux::curl::debug::trace-ids      # --trace-ids: add connection/transfer IDs to trace — disambiguate parallel transfers (curl 8.2+)
topic::linux::curl::debug::stderr-to-file # 2>debug.txt: redirect stderr (verbose) to file; keep stdout clean
topic::linux::curl::debug::write-out-timing # -w "dns:%{time_namelookup} connect:%{time_connect} ttfb:%{time_starttransfer} total:%{time_total}\n": full timing breakdown
topic::linux::curl::debug::write-out-all  # -w "%{json}" -o /dev/null: get all metadata as JSON, discard body
topic::linux::curl::debug::http-version   # -w "%{http_version}": confirm which HTTP version was actually used
topic::linux::curl::debug::resolve-override # --resolve host:443:IP -v: force specific IP + verbose to diagnose DNS/routing issues
topic::linux::curl::debug::interface-bind # --interface eth0 -v: confirm which interface is being used for egress
topic::linux::curl::debug::no-alpn-test   # --no-alpn: disable ALPN to force HTTP/1.1 and isolate HTTP/2 issues
topic::linux::curl::debug::dry-run        # no dry-run flag: use -v + redirect to /dev/null to inspect without saving output
```

---

## HTTPie

The human-friendly HTTP CLI (`http`/`https`): the request-item separator
syntax, JSON-first bodies, sessions, auth plugins, TLS, output control,
offline mode, scripting patterns, and the HTTPie-vs-curl decision guide.
Targets HTTPie 3.x. Pairs with `curl::concepts::vs-httpie` above.

### Core Concepts

```
topic::linux::httpie::concepts::what      # HTTPie: human-friendly HTTP CLI; sensible JSON defaults; colored, formatted output
topic::linux::httpie::concepts::commands  # two binaries: `http` (defaults to http://) and `https` (defaults to https://)
topic::linux::httpie::concepts::philosophy # design philosophy: API testing first; readable defaults over scriptability
topic::linux::httpie::concepts::positional-args # positional args: [METHOD] URL [REQUEST_ITEM ...] — method is optional
topic::linux::httpie::concepts::implicit-method # implicit method: GET if no body items, POST if any body items present
topic::linux::httpie::concepts::default-content-type # default Content-Type: application/json when JSON body items used; auto-set Accept: application/json
topic::linux::httpie::concepts::output-default # default output: pretty-printed, syntax-highlighted, headers + body when stdout is a TTY
topic::linux::httpie::concepts::piped-default # piped output: no color, no formatting, body only — automatic when stdout is not a TTY
topic::linux::httpie::concepts::exit-codes # exit codes: 0 success; 1 generic; 2 timeout; 3 too-many-redirects; 4 HTTP 3xx; 5 HTTP 4xx; 6 HTTP 5xx (with --check-status)
topic::linux::httpie::concepts::python    # built on Python `requests`; cross-platform; install via pip / brew / apt / choco
topic::linux::httpie::concepts::vs-curl   # HTTPie vs curl: HTTPie ergonomic and JSON-first; curl ubiquitous and protocol-broad
```

---

### Command Anatomy

```
topic::linux::httpie::cmd::structure      # http [FLAGS] [METHOD] URL [REQUEST_ITEM ...] — flags before METHOD, items after URL
topic::linux::httpie::cmd::https-alias    # https example.com === http https://example.com — saves four characters
topic::linux::httpie::cmd::scheme-default # default scheme: http:// when omitted (use `https` for the secure default)
topic::linux::httpie::cmd::localhost-shortcut # :8080/path === http://localhost:8080/path — colon-prefix shortcut
topic::linux::httpie::cmd::host-shortcut  # api.example.com:/users — implicit http:// scheme
topic::linux::httpie::cmd::method-omitted # http example.com → GET; http example.com name=Alice → POST
topic::linux::httpie::cmd::quote-special-chars # quote URLs and items containing special chars; shell-escape brackets, ampersands
topic::linux::httpie::cmd::stdin-body     # echo '{"k":"v"}' | http POST URL — stdin becomes raw request body
```

---

### HTTP Methods

```
topic::linux::httpie::method::get         # GET (default when no body items): http example.com
topic::linux::httpie::method::post        # POST (default when body items present): http POST URL key=value
topic::linux::httpie::method::put         # PUT explicitly: http PUT URL key=value
topic::linux::httpie::method::patch       # PATCH explicitly: http PATCH URL key=value
topic::linux::httpie::method::delete      # DELETE: http DELETE URL
topic::linux::httpie::method::head        # HEAD: http HEAD URL — headers only response
topic::linux::httpie::method::options     # OPTIONS: http OPTIONS URL — discover allowed methods, CORS preflight
topic::linux::httpie::method::custom      # arbitrary method strings work: http PROPFIND URL
```

---

### Request Items — the HTTPie Syntax

The signature feature of HTTPie. Five kinds of request items, each with a
distinct separator. Mastering this syntax is the single biggest win HTTPie
offers over curl.

```
topic::linux::httpie::items::overview     # five separators: : == = := @ — header, query, JSON string, JSON raw, file upload
topic::linux::httpie::items::header       # Name:Value — request header (e.g. Authorization:'Bearer xxx')
topic::linux::httpie::items::header-empty # Name: — empty header value; passes empty string
topic::linux::httpie::items::header-remove # Name:: (double colon) — removes a default header that HTTPie would otherwise send
topic::linux::httpie::items::query        # name==value — URL query parameter (appears in ?name=value)
topic::linux::httpie::items::query-list   # tag==a tag==b — repeated == produces ?tag=a&tag=b
topic::linux::httpie::items::data-string  # name=value — JSON body string field: {"name": "value"}
topic::linux::httpie::items::data-raw-json # name:=value — raw JSON: name:='[1,2,3]', count:=42, active:=true, payload:='{"k":"v"}'
topic::linux::httpie::items::data-from-file # name=@/path — string field with file CONTENTS as the value
topic::linux::httpie::items::data-json-from-file # name:=@/path/to.json — raw JSON field loaded from file (parsed, not stringified)
topic::linux::httpie::items::file-upload  # name@/path — multipart file upload (forces multipart/form-data); MIME auto-detected
topic::linux::httpie::items::file-upload-type # name@/path;type=image/png — explicit MIME type on upload
topic::linux::httpie::items::escaping-separator # to send literal = in a value: name\=value — backslash escapes the separator
topic::linux::httpie::items::nested-json  # nested JSON via dot/bracket: address[city]=Berlin tags[]:=1 tags[]:=2 (HTTPie 3.0+ nested-json mode)
topic::linux::httpie::items::nested-mode  # --raw / --no-nested-json: disable nested syntax for keys with literal [] or .
```

---

### Headers

```
topic::linux::httpie::headers::set        # Name:Value request item: Authorization:'Bearer xxx'
topic::linux::httpie::headers::default    # default headers HTTPie sends: Host, User-Agent: HTTPie/X, Accept-Encoding: gzip,deflate, Accept: */*
topic::linux::httpie::headers::content-type # auto-set Content-Type: application/json when JSON items used; multipart/form-data for files; --form sets x-www-form-urlencoded
topic::linux::httpie::headers::accept-default # default Accept: */* (overridden to application/json automatically when JSON body items used)
topic::linux::httpie::headers::override-default # override default header: 'User-Agent:my-script/1.0' as a request item
topic::linux::httpie::headers::remove-default # remove default header: 'User-Agent:' (empty value) does NOT remove; use 'User-Agent::' (double-colon)
topic::linux::httpie::headers::host       # 'Host:other.example.com' — override Host for vhost testing
topic::linux::httpie::headers::traceparent # custom trace headers: 'traceparent:00-...' — pass through to instrumented services
```

---

### Query Parameters

```
topic::linux::httpie::query::single       # name==value: appended as ?name=value
topic::linux::httpie::query::multiple     # multiple distinct: page==1 size==20 → ?page=1&size=20
topic::linux::httpie::query::repeated     # repeated key: tag==red tag==blue → ?tag=red&tag=blue (PHP-style multi-value)
topic::linux::httpie::query::existing-url # existing query string in URL preserved; == items append, do not replace
topic::linux::httpie::query::encoding     # values are URL-encoded automatically; spaces, special chars handled correctly
topic::linux::httpie::query::empty-value  # empty value: name== → ?name= (key with no value)
```

---

### Request Body — JSON

```
topic::linux::httpie::json::default-mode  # JSON is the default body format: any = or := item produces a JSON body
topic::linux::httpie::json::string-field  # name=Alice → {"name": "Alice"} — value treated as string
topic::linux::httpie::json::raw-number    # count:=42 → {"count": 42} — := preserves numeric type
topic::linux::httpie::json::raw-bool      # active:=true admin:=false → boolean JSON values
topic::linux::httpie::json::raw-null      # value:=null → JSON null
topic::linux::httpie::json::raw-array     # tags:='["a","b"]' → array; or nested-mode: tags[]:=a tags[]:=b
topic::linux::httpie::json::raw-object    # config:='{"key":"value"}' → embedded object
topic::linux::httpie::json::nested-key-dot # user.name=Alice → {"user": {"name": "Alice"}} (nested-json mode)
topic::linux::httpie::json::nested-key-bracket # users[0][name]=Alice → array-of-object syntax (nested-json mode)
topic::linux::httpie::json::content-type-auto # Content-Type: application/json set automatically; Accept also set to JSON
topic::linux::httpie::json::raw-body      # --raw 'string' or stdin pipe: send literal raw body without JSON wrapping
topic::linux::httpie::json::file-as-body  # @file (no name=) is NOT supported; use --raw with stdin redirection: < file http POST URL
```

---

### Request Body — Forms and Multipart

```
topic::linux::httpie::form::flag          # --form / -f: switch from JSON to application/x-www-form-urlencoded
topic::linux::httpie::form::with-flag     # http -f POST URL name=Alice age=30 → form body name=Alice&age=30
topic::linux::httpie::form::raw-not-allowed # := items are NOT valid in --form mode (form values are always strings)
topic::linux::httpie::form::multipart-flag # --multipart: force multipart/form-data even without file uploads
topic::linux::httpie::form::auto-multipart # implicit multipart: any name@/path file item triggers multipart automatically
topic::linux::httpie::form::file-and-fields # mix in one request: photo@/img.png caption=Trip — file plus form fields
topic::linux::httpie::form::boundary      # --boundary 'xxx': set explicit multipart boundary string (rare)
```

---

### File Upload and Download

```
topic::linux::httpie::file::upload        # photo@/path/file.jpg — multipart upload with auto-detected MIME
topic::linux::httpie::file::upload-mime   # photo@/path/file.bin;type=application/octet-stream — explicit MIME
topic::linux::httpie::file::upload-multiple # multiple files: a@/p1 b@/p2 — each becomes its own multipart part
topic::linux::httpie::file::download-flag # --download / -d: save response body to file instead of printing
topic::linux::httpie::file::download-output # --output FILE / -o FILE: explicit destination filename
topic::linux::httpie::file::download-resume # --continue / -c: resume interrupted download (Range: bytes= header)
topic::linux::httpie::file::download-default-name # default download filename: from Content-Disposition or URL last segment
topic::linux::httpie::file::download-progress # progress bar shown automatically when --download used (suppress with --quiet)
topic::linux::httpie::file::stdin-as-body # < file http POST URL: shell redirection sends file as raw request body
```

---

### Authentication

```
topic::linux::httpie::auth::flag          # --auth user:pass / -a user:pass: built-in auth credential
topic::linux::httpie::auth::basic         # default --auth-type=basic: HTTP Basic auth via Authorization header
topic::linux::httpie::auth::digest        # --auth-type=digest: HTTP Digest auth (challenge/response)
topic::linux::httpie::auth::bearer        # --auth-type=bearer --auth=TOKEN: Authorization: Bearer TOKEN (HTTPie 3.0+)
topic::linux::httpie::auth::prompt        # --auth user (no colon): HTTPie prompts for password; no password in shell history
topic::linux::httpie::auth::no-prompt     # --auth=user: prevent prompt (still passes empty password)
topic::linux::httpie::auth::env-creds     # --auth=user:$PASS — interpolate password from env; shell expands before HTTPie sees it
topic::linux::httpie::auth::header-direct # alternative: 'Authorization:Bearer xxx' as a header item (no auth-type needed)
topic::linux::httpie::auth::plugin-jwt    # httpie-jwt-auth plugin: --auth-type=jwt --auth=TOKEN — automatic Bearer prefix
topic::linux::httpie::auth::plugin-aws    # httpie-aws-auth plugin: AWS SigV4 signing — --auth-type=aws4hmacsha256
topic::linux::httpie::auth::plugin-oauth1 # httpie-oauth plugin: OAuth1 signing for legacy APIs (Twitter v1, etc.)
topic::linux::httpie::auth::plugin-negotiate # httpie-negotiate plugin: SPNEGO/Kerberos auth for Windows/AD endpoints
topic::linux::httpie::auth::plugin-listing # httpie plugins list — show installed auth plugins and their auth-types
```

---

### Sessions

Sessions are HTTPie's headline workflow feature: persist cookies, headers, and
auth across multiple invocations. Stored as JSON files under `~/.config/httpie/sessions/`.

```
topic::linux::httpie::sessions::concept   # session: persisted bag of cookies + headers + auth across invocations
topic::linux::httpie::sessions::named     # --session=NAME: scoped to host:port; stored in ~/.config/httpie/sessions/HOST/NAME.json
topic::linux::httpie::sessions::file-path # --session=/path/to/file.json: explicit file path (host-independent)
topic::linux::httpie::sessions::read-only # --session-read-only=NAME: use session, don't update it after the request
topic::linux::httpie::sessions::login-flow # typical flow: 1st call with --session=NAME --auth=... captures cookie/auth; subsequent calls reuse
topic::linux::httpie::sessions::edit      # edit ~/.config/httpie/sessions/HOST/NAME.json directly to inspect or tweak stored state
topic::linux::httpie::sessions::clear     # rm the JSON file (or `httpie sessions remove`) — no built-in invalidation API
topic::linux::httpie::sessions::cli-mgmt  # `httpie sessions list HOST` / `httpie sessions show HOST NAME` / `httpie sessions delete HOST NAME` (HTTPie 3.x)
topic::linux::httpie::sessions::headers-only # session stores headers + cookies + auth — NOT URL, body, or query params
topic::linux::httpie::sessions::vs-curl   # HTTPie sessions vs curl --cookie-jar: HTTPie also persists headers + auth, not just cookies
```

---

### Cookies

```
topic::linux::httpie::cookies::send       # 'Cookie:name=value;k2=v2' as a header item
topic::linux::httpie::cookies::receive    # response cookies parsed and shown in pretty output; stored in session if active
topic::linux::httpie::cookies::session    # use --session=NAME to persist cookies between calls — preferred over manual Cookie:
topic::linux::httpie::cookies::no-cookie-jar # HTTPie has no equivalent to curl's --cookie-jar; sessions are the cookie-jar mechanism
```

---

### TLS and Certificates

```
topic::linux::httpie::tls::default        # HTTPS verifies server cert against system CA bundle by default
topic::linux::httpie::tls::verify-no      # --verify=no: skip server cert verification — NEVER use in production
topic::linux::httpie::tls::verify-cabundle # --verify=/path/to/ca.pem: trust a specific CA bundle (self-signed, internal CA)
topic::linux::httpie::tls::cert           # --cert=/path/to/cert.pem: client certificate for mTLS
topic::linux::httpie::tls::cert-key       # --cert-key=/path/to/key.pem: private key for client cert; paired with --cert
topic::linux::httpie::tls::cert-key-password # --cert-key-pass=PASSPHRASE: passphrase for encrypted private key (HTTPie 3.0+)
topic::linux::httpie::tls::ssl            # --ssl=auto|tls1|tls1.1|tls1.2|tls1.3: pin minimum TLS version
topic::linux::httpie::tls::ciphers        # --ciphers='HIGH:!aNULL:!MD5': restrict TLS cipher suites
topic::linux::httpie::tls::sni            # SNI is sent automatically; cannot be disabled via flag (use curl if you need SNI control)
topic::linux::httpie::tls::env-cabundle   # REQUESTS_CA_BUNDLE / CURL_CA_BUNDLE env vars: alternate CA bundle path; honored by HTTPie
```

---

### Redirects

```
topic::linux::httpie::redirect::follow    # --follow / -F: follow 3xx redirects (HTTPie does NOT follow by default)
topic::linux::httpie::redirect::max       # --max-redirects=N: cap on redirect chain (default 30)
topic::linux::httpie::redirect::all       # --all: print intermediate request/response pairs along the redirect chain
topic::linux::httpie::redirect::history-print # --history-print=HBhb: control which parts of intermediate redirects to print
topic::linux::httpie::redirect::no-follow # default behavior: HTTPie shows the 3xx response; combine with --check-status for exit code
```

---

### Proxy

```
topic::linux::httpie::proxy::http         # --proxy=http:http://proxy:port: HTTP proxy for http://
topic::linux::httpie::proxy::https        # --proxy=https:http://proxy:port: HTTP proxy for https://
topic::linux::httpie::proxy::all          # --proxy=all:http://proxy:port: proxy for all schemes (HTTPie 2.0+)
topic::linux::httpie::proxy::auth         # --proxy=http:http://user:pass@proxy:port: embed credentials in proxy URL
topic::linux::httpie::proxy::env          # respects HTTP_PROXY, HTTPS_PROXY, NO_PROXY env vars (via `requests` library)
topic::linux::httpie::proxy::no-env       # --no-env: ignore proxy environment variables for this invocation
topic::linux::httpie::proxy::socks        # SOCKS proxy: install httpie[socks] extra; --proxy=https:socks5://proxy:1080
```

---

### Output Control

```
topic::linux::httpie::output::print       # --print=HBhb: 4-letter spec — H request headers, B request body, h response headers, b response body
topic::linux::httpie::output::print-default-tty # default --print on TTY: hb (response headers + response body)
topic::linux::httpie::output::print-default-pipe # default --print piped: b (response body only)
topic::linux::httpie::output::headers     # --headers / -h: shorthand for --print=h (response headers only)
topic::linux::httpie::output::body        # --body / -b: shorthand for --print=b (response body only)
topic::linux::httpie::output::verbose     # --verbose / -v: shorthand for --print=HBhb (full request and response)
topic::linux::httpie::output::all         # --all: include intermediate redirect responses (paired with --follow)
topic::linux::httpie::output::quiet       # --quiet / -q: suppress all output to stdout/stderr; -qq also suppresses progress bar
topic::linux::httpie::output::output-file # --output FILE / -o FILE: write body to file instead of stdout
topic::linux::httpie::output::download-mode # --download / -d: implicit --output, progress bar, resume support
topic::linux::httpie::output::check-status # --check-status: exit non-zero on HTTP 3xx/4xx/5xx (3, 4, 5 specifically)
topic::linux::httpie::output::ignore-stdin # --ignore-stdin: do not read body from stdin even if piped (CI environments)
```

---

### Pretty Printing and Formatting

```
topic::linux::httpie::pretty::flag        # --pretty=all|colors|format|none: control pretty-printing
topic::linux::httpie::pretty::all         # --pretty=all: color + reformat (default on TTY)
topic::linux::httpie::pretty::colors      # --pretty=colors: syntax-highlight, no whitespace reformatting
topic::linux::httpie::pretty::format      # --pretty=format: reformat (indent JSON, sort headers), no color
topic::linux::httpie::pretty::none        # --pretty=none: raw byte stream; default when piped
topic::linux::httpie::pretty::style       # --style=monokai|solarized|dracula|...: color theme; `httpie cli plugins list` shows available
topic::linux::httpie::pretty::format-options # --format-options=json.sort_keys:true,xml.format:true: per-formatter tuning
topic::linux::httpie::pretty::sort-headers # default formatting sorts headers; disable with --format-options=headers.sort:false
topic::linux::httpie::pretty::json-indent # --format-options=json.indent:4: control JSON indentation width
topic::linux::httpie::pretty::xml-format  # XML pretty-printing supported automatically when Content-Type indicates XML
topic::linux::httpie::pretty::pager       # --output | less is awkward; use --pretty=none or pipe through less -R for ANSI color
```

---

### Streaming

```
topic::linux::httpie::stream::flag        # --stream / -S: print response body as it arrives (no buffering)
topic::linux::httpie::stream::sse         # use case: Server-Sent Events — each `data:` line streamed in real time
topic::linux::httpie::stream::ndjson      # use case: NDJSON / JSON-Lines APIs — each line as it arrives
topic::linux::httpie::stream::log-tailing # use case: tail-style log endpoints over HTTP
topic::linux::httpie::stream::limitations # streaming disables --pretty=format reformatting (cannot reformat partial JSON)
```

---

### Offline Mode and Request Inspection

```
topic::linux::httpie::offline::flag       # --offline: build the full HTTP request and print it WITHOUT sending
topic::linux::httpie::offline::use-case   # use case: inspect generated headers/body before committing; use as request generator
topic::linux::httpie::offline::piping     # --offline | curl --data-binary @-: build with HTTPie ergonomics, send with curl scriptability
topic::linux::httpie::offline::vs-verbose # --offline replaces --verbose for "show me what you'd send" — no network round-trip
```

---

### Configuration

```
topic::linux::httpie::config::file        # ~/.config/httpie/config.json — global default config (Linux/macOS)
topic::linux::httpie::config::default-options # config "default_options" array: ["--style=monokai", "--max-redirects=20"] applied automatically
topic::linux::httpie::config::env-creds   # token via env: --auth="$TOKEN" or 'Authorization:Bearer '$TOKEN — never hardcode secrets in config
topic::linux::httpie::config::xdg         # XDG_CONFIG_HOME respected; HTTPIE_CONFIG_DIR overrides for non-XDG setups
topic::linux::httpie::config::session-storage # sessions live under <config-dir>/sessions/<host>/<name>.json
topic::linux::httpie::config::env-vars    # HTTPIE_CONFIG_DIR, HTTPIE_DEFAULT_OPTIONS — env-level overrides
```

---

### Plugins

```
topic::linux::httpie::plugins::cli        # `httpie plugins install/uninstall/list/upgrade NAME`: built-in plugin manager (HTTPie 3.x)
topic::linux::httpie::plugins::pip-install # alternative: pip install httpie-pluginname into HTTPie's virtualenv (legacy approach)
topic::linux::httpie::plugins::auth-type  # auth plugins register new --auth-type values (jwt, oauth, aws, negotiate)
topic::linux::httpie::plugins::transport  # transport plugins: alternative network layers (e.g. local Unix socket plugins)
topic::linux::httpie::plugins::format     # format plugins: handle additional Content-Types in --pretty (msgpack, protobuf)
topic::linux::httpie::plugins::converter  # converter plugins: transform request/response bodies (e.g. compression formats)
topic::linux::httpie::plugins::common-plugins # popular: httpie-jwt-auth, httpie-aws-auth, httpie-oauth, httpie-edit
```

---

### Scripting Patterns

```
topic::linux::httpie::scripting::status-only # http --check-status -h example.com >/dev/null && echo "ok"
topic::linux::httpie::scripting::body-capture # BODY=$(http --body GET URL) — capture body in variable; --body suppresses headers
topic::linux::httpie::scripting::status-capture # http --print=h URL | grep '^HTTP' — extract status line; or use --check-status + $? exit code
topic::linux::httpie::scripting::jq-pipe  # http GET URL | jq '.field' — pipe JSON response into jq for extraction
topic::linux::httpie::scripting::heredoc-stdin # http POST URL <<EOF ... EOF — heredoc as raw request body (no = items)
topic::linux::httpie::scripting::env-token # http GET URL "Authorization:Bearer $API_TOKEN" — interpolate from env, never hardcode
topic::linux::httpie::scripting::ignore-stdin # http --ignore-stdin: prevent body=stdin in CI where stdin may be open but unintended
topic::linux::httpie::scripting::no-color # --pretty=none or HTTPIE_FORCE_COLORS=0: ensure no ANSI bytes in piped output
topic::linux::httpie::scripting::session-ci # --session=/tmp/ci-session.json: ephemeral session file in CI; clean up at end
topic::linux::httpie::scripting::offline-build # http --offline ... | curl --data-binary @- URL — generate with HTTPie, ship with curl
topic::linux::httpie::scripting::retry-shell # HTTPie has no built-in retry; wrap in shell loop: until http -q URL; do sleep 5; done
topic::linux::httpie::scripting::no-history # read -rs PASS; http -a "user:$PASS" URL — prompt for password, no shell history
```

---

### HTTPie vs curl Decision Guide

```
topic::linux::httpie::vs-curl::interactive # HTTPie wins for interactive API exploration: defaults, color, JSON-first
topic::linux::httpie::vs-curl::scripting  # curl wins for production scripts: ubiquitous, stable, no Python runtime, broader protocol support
topic::linux::httpie::vs-curl::ci         # curl preferred in CI: pre-installed, deterministic; HTTPie needs install + Python
topic::linux::httpie::vs-curl::json-body  # HTTPie's = / := syntax much faster than curl's -d '{"key":"value"}' with manual quoting
topic::linux::httpie::vs-curl::diagnostics # curl --verbose more detailed for TLS/handshake debugging; HTTPie --verbose for HTTP layer
topic::linux::httpie::vs-curl::sessions   # HTTPie sessions are higher-level than curl --cookie-jar; carry headers + auth too
topic::linux::httpie::vs-curl::install    # curl ships with every OS; HTTPie requires Python + pip/brew/apt install
topic::linux::httpie::vs-curl::performance # curl has lower startup overhead; HTTPie's Python startup ~100-300ms slower
topic::linux::httpie::vs-curl::protocol-breadth # curl supports FTP/SMTP/IMAP/...; HTTPie is HTTP-only
topic::linux::httpie::vs-curl::pipeline   # curl better for binary pipelines; HTTPie auto-formats JSON which can corrupt binary streams
```

---

### Debugging

```
topic::linux::httpie::debug::verbose      # --verbose / -v: print full request and full response (--print=HBhb)
topic::linux::httpie::debug::offline      # --offline: see what HTTPie would send without sending (header inspection)
topic::linux::httpie::debug::print-request # --print=HB: print request headers and body only — confirm what you're sending
topic::linux::httpie::debug::print-status # --print=h: response headers + status line — quick confirmation of routing
topic::linux::httpie::debug::traceback    # --traceback / --debug: full Python traceback on error — diagnose plugin issues
topic::linux::httpie::debug::check-status # --check-status: maps HTTP class → exit code; combine with set -e for fail-fast scripts
topic::linux::httpie::debug::no-pretty-binary # --pretty=none for binary responses: avoid corrupting bytes with format/color
topic::linux::httpie::debug::ssl-issue    # SSL errors: try --verify=no first to confirm it IS the cert; then fix with --verify=/ca.pem
topic::linux::httpie::debug::resolve-curl # HTTPie has no --resolve equivalent; for IP-pinning fall back to curl --resolve
topic::linux::httpie::debug::http2-not-default # HTTPie 3.x uses HTTP/1.1 by default; HTTP/2 support is plugin-based; check curl for HTTP/2 issues
```

---

### Search Examples

#### By topic

```
# All HTTPie cards
tag:topic::linux::httpie*

# Request-item syntax (the headline feature)
tag:topic::linux::httpie::items*

# Sessions workflow
tag:topic::linux::httpie::sessions*

# Authentication including plugins
tag:topic::linux::httpie::auth*

# JSON body handling
tag:topic::linux::httpie::json*

# Pretty printing and output control
tag:topic::linux::httpie::pretty* or tag:topic::linux::httpie::output*

# HTTPie ↔ curl comparison decks
tag:topic::linux::httpie::vs-curl* or tag:topic::linux::curl::concepts::vs-httpie

# Scripting and CI patterns
tag:topic::linux::httpie::scripting*
```

#### Cross-tool — building HTTP fluency

```
# Both curl and HTTPie at apply level
(tag:topic::linux::curl* OR tag:topic::linux::httpie*) tag:bloom::apply

# Authentication across tools
(tag:topic::linux::curl::auth* OR tag:topic::linux::httpie::auth*)
```

---

## ssh-keygen

Key pairs, passphrases, fingerprints, `known_hosts` repair, host keys, SSH
certificates (CA workflow), revocation lists, FIDO hardware keys, and SSHSIG
file signing. `svc::ssh::*` ([Network Services](#network-services)) covers the sshd server side; the `ssh::*`
subtree above covers the client. Targets OpenSSH 8.x/9.x.

### Core Concepts

```
topic::linux::ssh-keygen::concepts::what  # ssh-keygen: OpenSSH tool to generate, manage, and convert SSH authentication keys and certificates
topic::linux::ssh-keygen::concepts::keypair # asymmetric pair: private key (secret, stays local) + public key (.pub, shared, goes in authorized_keys)
topic::linux::ssh-keygen::concepts::default-files # default paths: ~/.ssh/id_ed25519 (private) and id_ed25519.pub (public); -f overrides
topic::linux::ssh-keygen::concepts::authorized-keys # public key is appended to the server's ~/.ssh/authorized_keys to grant that key access
topic::linux::ssh-keygen::concepts::permissions # ~/.ssh must be 700, private keys 600; OpenSSH refuses to use keys with overly open permissions
topic::linux::ssh-keygen::concepts::trust-model # SSH = trust on first use (known_hosts) or an SSH CA; no global root CAs like X.509/TLS
topic::linux::ssh-keygen::concepts::openssh-format # modern OpenSSH private-key format (default since 7.8): `BEGIN OPENSSH PRIVATE KEY`, bcrypt-protected
topic::linux::ssh-keygen::concepts::vs-openssl # ssh-keygen makes SSH keys/certs; openssl makes X.509/TLS — different formats, different trust systems
```

---

### Key Generation

```
topic::linux::ssh-keygen::gen::ed25519    # `ssh-keygen -t ed25519`: the recommended default — small, fast, secure; no key-size choice
topic::linux::ssh-keygen::gen::rsa        # `ssh-keygen -t rsa -b 4096`: RSA 4096-bit when Ed25519 is unsupported by an old server
topic::linux::ssh-keygen::gen::comment    # `-C "user@host"` / `-C "key for CI"`: label appended to the public key — identify the key's owner/purpose
topic::linux::ssh-keygen::gen::output-file # `-f ~/.ssh/id_work`: write to a named file instead of the default — keep multiple keys
topic::linux::ssh-keygen::gen::overwrite-prompt # ssh-keygen prompts before overwriting an existing key file — answering yes destroys the old private key
topic::linux::ssh-keygen::gen::no-passphrase # `-N ""`: empty passphrase (unattended/CI use); convenience vs the risk of an unprotected key on disk
topic::linux::ssh-keygen::gen::rounds     # `-a 100`: KDF rounds for the bcrypt passphrase — higher = slower brute force on a stolen key
topic::linux::ssh-keygen::gen::kdf-default # Ed25519 keys always use the bcrypt KDF format; -a controls its work factor
topic::linux::ssh-keygen::gen::non-interactive # `ssh-keygen -t ed25519 -f key -N "" -C "ci" -q`: fully scripted generation with no prompts
```

---

### Key Types and Algorithms

```
topic::linux::ssh-keygen::types::ed25519  # Ed25519 (EdDSA, Curve25519): modern default — 256-bit, fast, fixed size, resistant to bad-RNG issues
topic::linux::ssh-keygen::types::rsa      # RSA: widely compatible; use 4096 bits; larger and slower than Ed25519 but universally accepted
topic::linux::ssh-keygen::types::ecdsa    # ECDSA (nistp256/384/521): smaller than RSA but NIST-curve trust concerns; prefer Ed25519
topic::linux::ssh-keygen::types::ed25519-sk # ed25519-sk: Ed25519 backed by a FIDO/U2F security key (-sk suffix); private key half lives on the hardware
topic::linux::ssh-keygen::types::ecdsa-sk # ecdsa-sk: ECDSA variant for FIDO authenticators that don't support Ed25519
topic::linux::ssh-keygen::types::dsa-removed # DSA (ssh-dss): obsolete and insecure; removed/disabled in modern OpenSSH — never generate
topic::linux::ssh-keygen::types::choosing # default to Ed25519; RSA-4096 for legacy compatibility; -sk types for phishing-resistant hardware auth
topic::linux::ssh-keygen::types::rsa-sha2 # RSA keys sign with rsa-sha2-256/512 in modern OpenSSH; the old ssh-rsa (SHA-1) signature is deprecated
```

---

### Passphrase Management

```
topic::linux::ssh-keygen::passphrase::purpose # passphrase encrypts the private key at rest — a stolen key file is useless without it
topic::linux::ssh-keygen::passphrase::change # `ssh-keygen -p -f key`: change (or add/remove) the passphrase on an existing private key
topic::linux::ssh-keygen::passphrase::old-new # `-p -P oldpass -N newpass -f key`: non-interactive passphrase change for automation
topic::linux::ssh-keygen::passphrase::remove # `ssh-keygen -p -N "" -f key`: strip the passphrase (e.g. for an automated key) — weigh the risk
topic::linux::ssh-keygen::passphrase::agent # ssh-agent caches the decrypted key so you enter the passphrase once per session; `ssh-add key`
topic::linux::ssh-keygen::passphrase::rounds # `ssh-keygen -p -a 200 -f key`: re-encrypt with more KDF rounds to harden an existing key
topic::linux::ssh-keygen::passphrase::forgot # a forgotten passphrase is unrecoverable — generate a new key and re-deploy the public half
```

---

### Inspecting Keys

```
topic::linux::ssh-keygen::inspect::public-line # `ssh-keygen -y -f privkey`: regenerate the public key line from a private key (e.g. lost .pub)
topic::linux::ssh-keygen::inspect::comment # `ssh-keygen -c -f key`: change the comment on a key without regenerating it
topic::linux::ssh-keygen::inspect::cert-details # `ssh-keygen -L -f cert.pub`: print a certificate's principals, validity, options, and serial
topic::linux::ssh-keygen::inspect::key-bits # `ssh-keygen -l -f key` also shows the key's bit length and algorithm next to the fingerprint
topic::linux::ssh-keygen::inspect::pub-vs-priv # `-y` derives public from private; you cannot derive the private key from the public key
```

---

### Fingerprints

```
topic::linux::ssh-keygen::fingerprint::show # `ssh-keygen -l -f key.pub`: print the key fingerprint (SHA256 by default in modern OpenSSH)
topic::linux::ssh-keygen::fingerprint::sha256 # SHA256 fingerprints: `SHA256:base64...` — the default and the one shown on first connection
topic::linux::ssh-keygen::fingerprint::md5 # `-E md5`: legacy hex MD5 fingerprint (`MD5:aa:bb:...`) — only for matching old records
topic::linux::ssh-keygen::fingerprint::randomart # `-v`: ASCII-art "randomart" image of the fingerprint — visual comparison aid
topic::linux::ssh-keygen::fingerprint::verify-host # compare the server's advertised fingerprint against an out-of-band value before trusting on first connect
topic::linux::ssh-keygen::fingerprint::of-known # `ssh-keygen -lf ~/.ssh/known_hosts`: list fingerprints of all stored host keys
```

---

### Format Conversion

```
topic::linux::ssh-keygen::convert::to-pem # `ssh-keygen -p -m PEM -f key`: rewrite the private key in classic PEM format (older tools/libraries)
topic::linux::ssh-keygen::convert::to-rfc4716 # `ssh-keygen -e -f key.pub`: export public key to RFC4716 (SSH2) format — `BEGIN SSH2 PUBLIC KEY`
topic::linux::ssh-keygen::convert::to-pkcs8 # `ssh-keygen -e -m PKCS8 -f key.pub`: export public key as PKCS#8 for interop with other crypto tools
topic::linux::ssh-keygen::convert::import # `ssh-keygen -i -f ssh2.pub`: import an RFC4716/PKCS8 public key back into OpenSSH one-line format
topic::linux::ssh-keygen::convert::format-flag # `-m RFC4716|PKCS8|PEM`: select the conversion format for -e/-i and the storage format for -p
topic::linux::ssh-keygen::convert::ppk-note # PuTTY .ppk is not an ssh-keygen format — use PuTTYgen/`puttygen` to convert between .ppk and OpenSSH
```

---

### Known Hosts

```
topic::linux::ssh-keygen::known::what     # ~/.ssh/known_hosts: cache of host public keys; SSH warns/aborts if a host's key later changes (MITM signal)
topic::linux::ssh-keygen::known::remove   # `ssh-keygen -R hostname`: remove a host's entry after a legitimate key change or rebuild
topic::linux::ssh-keygen::known::find     # `ssh-keygen -F hostname`: find and print a host's entry in known_hosts
topic::linux::ssh-keygen::known::hashed   # `ssh-keygen -H`: hash hostnames in known_hosts so the file doesn't leak which hosts you connect to
topic::linux::ssh-keygen::known::mismatch-warning # "REMOTE HOST IDENTIFICATION HAS CHANGED": stored key ≠ presented key; investigate before running -R
topic::linux::ssh-keygen::known::scan     # `ssh-keyscan host >> known_hosts`: pre-populate host keys (ssh-keyscan is a sibling tool, not ssh-keygen)
topic::linux::ssh-keygen::known::line-format # entry format: `hostname[,ip] keytype base64key`; one host key per line
```

---

### Host Keys

```
topic::linux::ssh-keygen::hostkey::what   # host keys: the server's own key pair (/etc/ssh/ssh_host_*) proving the server's identity to clients
topic::linux::ssh-keygen::hostkey::generate-all # `ssh-keygen -A`: generate any missing host keys for all default types — first-boot/provisioning step
topic::linux::ssh-keygen::hostkey::single # `ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""`: regenerate one host key (host keys have no passphrase)
topic::linux::ssh-keygen::hostkey::fingerprint # `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`: read a server's host-key fingerprint to publish out-of-band
topic::linux::ssh-keygen::hostkey::rotation # rotating host keys triggers client warnings; communicate the new fingerprint or use host certificates
```

---

### SSH Certificates (CA)

```
topic::linux::ssh-keygen::cert::concept   # SSH certificates: a CA signs a user/host key so the other side trusts it without per-key known_hosts/authorized_keys entries
topic::linux::ssh-keygen::cert::ca-key    # the CA is just an ssh-keygen key pair kept secure; its public key is configured as TrustedUserCAKeys / @cert-authority
topic::linux::ssh-keygen::cert::sign-user # `ssh-keygen -s ca_key -I id -n alice,bob -V +1d user.pub`: issue a user certificate with principals and validity
topic::linux::ssh-keygen::cert::sign-host # `ssh-keygen -s ca_key -h -I id -n host.example.com -V +52w host_key.pub`: issue a host certificate (-h marks it a host cert)
topic::linux::ssh-keygen::cert::principals # `-n name1,name2`: principals (usernames for user certs, hostnames for host certs) the cert is valid for
topic::linux::ssh-keygen::cert::validity  # `-V`: validity interval e.g. `+1d`, `-1h:+1w`, `always:forever` — short-lived user certs are the security win
topic::linux::ssh-keygen::cert::serial-identity # `-z serial` sets the serial (for KRL revocation); `-I` sets the key identity logged on the server
topic::linux::ssh-keygen::cert::options   # `-O`: certificate options/extensions e.g. force-command, source-address, no-port-forwarding, clear/permit-*
topic::linux::ssh-keygen::cert::inspect   # `ssh-keygen -L -f user-cert.pub`: read the issued cert — CA, principals, validity window, options, serial
topic::linux::ssh-keygen::cert::vs-x509   # SSH certs are simpler than X.509: no chains, no intermediates; one CA directly signs short-lived end certs
topic::linux::ssh-keygen::cert::why       # scales access: rotate/expire by re-signing; no editing authorized_keys/known_hosts across a fleet
```

---

### Key Revocation Lists

```
topic::linux::ssh-keygen::krl::concept    # KRL (Key Revocation List): compact binary list of revoked keys/certs the server checks via RevokedKeys
topic::linux::ssh-keygen::krl::generate   # `ssh-keygen -k -f revoked.krl key1.pub cert2.pub`: build a KRL from keys, certs, or serials
topic::linux::ssh-keygen::krl::update     # `ssh-keygen -k -u -f revoked.krl morekeys`: add entries to an existing KRL
topic::linux::ssh-keygen::krl::check      # `ssh-keygen -Q -f revoked.krl key.pub`: test whether a given key/cert is revoked by the KRL
topic::linux::ssh-keygen::krl::by-serial  # revoke certs by `serial: N` or `id: identity` lines — revoke a leaked cert without having its public key
```

---

### FIDO and Hardware-Backed Keys

```
topic::linux::ssh-keygen::fido::generate  # `ssh-keygen -t ed25519-sk`: create a FIDO-backed key; the private half is sealed in the security-key hardware
topic::linux::ssh-keygen::fido::touch     # `-O verify-required` / default touch: each authentication needs a physical touch — phishing/theft resistant
topic::linux::ssh-keygen::fido::resident  # `-O resident`: store a discoverable (resident) key on the FIDO device so it can be re-derived on another machine
topic::linux::ssh-keygen::fido::download  # `ssh-keygen -K`: download resident keys from an attached FIDO authenticator into the current directory
topic::linux::ssh-keygen::fido::key-handle # the on-disk -sk file is only a handle/credential; it is useless without the physical authenticator present
topic::linux::ssh-keygen::fido::pin       # `-O verify-required` may also require the device PIN in addition to touch for higher assurance
```

---

### Signing and Verification

```
topic::linux::ssh-keygen::sign::file      # `ssh-keygen -Y sign -f key -n namespace file`: sign an arbitrary file with an SSH key (SSHSIG format)
topic::linux::ssh-keygen::sign::namespace # `-n` namespace (e.g. `git`, `file`): domain-separates signatures so a git signature can't be reused elsewhere
topic::linux::ssh-keygen::sign::verify    # `ssh-keygen -Y verify -f allowed_signers -I identity -n ns -s sig < file`: verify an SSHSIG signature
topic::linux::ssh-keygen::sign::allowed-signers # allowed_signers file: maps identities (emails) to public keys for -Y verify; the SSH equivalent of a keyring
topic::linux::ssh-keygen::sign::git-commits # `git config gpg.format ssh` + signing key: SSH-key commit/tag signing uses this SSHSIG mechanism under the hood
topic::linux::ssh-keygen::sign::check-novalidate # `ssh-keygen -Y check-novalidate`: verify a signature is well-formed without checking the signer against allowed_signers
```

---

### Scripting and Automation

```
topic::linux::ssh-keygen::script::batch-gen # `ssh-keygen -t ed25519 -f key -N "" -q -C "ci"`: quiet, passphrase-less generation for CI/provisioning
topic::linux::ssh-keygen::script::deploy-pubkey # append the .pub to a server's authorized_keys (ssh-copy-id automates this) — never copy the private key
topic::linux::ssh-keygen::script::fingerprint-check # script host trust: `ssh-keyscan host | ssh-keygen -lf -` and compare to a known-good fingerprint
topic::linux::ssh-keygen::script::rotate  # rotation flow: generate new key → add new .pub to authorized_keys → test → remove old key entry
topic::linux::ssh-keygen::script::ephemeral-ci # CI pattern: generate an ephemeral key or short-lived SSH cert per job; never bake long-lived private keys into images
topic::linux::ssh-keygen::script::stdin-pipe # `-f -` / `-lf -`: read a key from stdin for fingerprinting in a pipeline
topic::linux::ssh-keygen::script::idempotent-gen # guard generation in scripts: only run ssh-keygen if the key file is absent, to avoid the overwrite prompt
```

---

## OpenSSL

The `openssl` CLI: key generation, CSRs, X.509 certificates, a minimal CA
workflow, format conversion (PEM/DER/PKCS#12), TLS debugging with `s_client`,
digests and HMAC, symmetric encryption, and randomness. Targets OpenSSL 3.x
(1.1.1 differences noted inline). The trust-store and PKI *system* view lives
in `sec::pki::*`.

### Core Concepts

```
topic::linux::openssl::concepts::what     # OpenSSL: toolkit + libraries (libssl, libcrypto) for TLS and general-purpose cryptography; CLI is the `openssl` command
topic::linux::openssl::concepts::subcommands # command structure: `openssl <subcommand> [options]` e.g. genpkey, req, x509, s_client, dgst, enc
topic::linux::openssl::concepts::help     # `openssl help` lists subcommands; `openssl <cmd> -help` shows options for one; `openssl list -commands`
topic::linux::openssl::concepts::version  # `openssl version`; -a shows build flags, OPENSSLDIR, platform; 3.x vs 1.1.1 behavior differs
topic::linux::openssl::concepts::pem-vs-der # PEM: Base64 with -----BEGIN/END----- headers (text); DER: raw binary ASN.1 — same data, different encoding
topic::linux::openssl::concepts::providers # OpenSSL 3.x providers: default, fips, legacy; legacy needed for old algos (RC4, MD5-based, 3DES in PKCS#12)
topic::linux::openssl::concepts::engine-vs-provider # 3.x replaces ENGINE with the provider API; -provider legacy enables deprecated algorithms
topic::linux::openssl::concepts::stdin-stdout # most subcommands read -in/-out files or default to stdin/stdout — composable in pipelines
topic::linux::openssl::concepts::asn1     # ASN.1: the structured data format underlying keys/certs; inspect with `openssl asn1parse`
```

---

### Private Keys

```
topic::linux::openssl::key::genpkey-rsa   # `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out key.pem`: modern key generation command
topic::linux::openssl::key::genpkey-ec    # `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ec.pem`: generate an EC private key
topic::linux::openssl::key::genpkey-ed25519 # `openssl genpkey -algorithm ED25519 -out ed.pem`: modern EdDSA key; no parameters needed
topic::linux::openssl::key::genrsa-legacy # `openssl genrsa -out key.pem 2048`: older RSA-only command; genpkey is preferred in 3.x
topic::linux::openssl::key::encrypt-key   # `-aes256` (genpkey/genrsa) or `openssl pkey -aes256`: encrypt the private key with a passphrase
topic::linux::openssl::key::remove-passphrase # `openssl pkey -in enc.pem -out plain.pem`: strip passphrase from a key (omit cipher) — prompts for old pass
topic::linux::openssl::key::extract-public # `openssl pkey -in key.pem -pubout -out pub.pem`: derive the public key from a private key
topic::linux::openssl::key::inspect       # `openssl pkey -in key.pem -text -noout`: print key parameters; -noout suppresses the PEM re-dump
topic::linux::openssl::key::check         # `openssl pkey -in key.pem -check`: validate the consistency of the key components
topic::linux::openssl::key::rsa-command   # `openssl rsa -in key.pem ...`: legacy RSA-specific equivalent of pkey; still common in scripts
topic::linux::openssl::key::bits-guidance # RSA 2048 min (3072+ for long-lived); EC P-256 ≈ RSA 3072 with smaller/faster keys
topic::linux::openssl::key::pkcs8         # `openssl pkcs8 -topk8 -in key.pem -out p8.pem`: convert to PKCS#8; -nocrypt for unencrypted
```

---

### Public Keys

```
topic::linux::openssl::pubkey::extract    # `openssl pkey -pubout`: write the public key in SubjectPublicKeyInfo PEM
topic::linux::openssl::pubkey::inspect    # `openssl pkey -pubin -in pub.pem -text -noout`: inspect a standalone public key
topic::linux::openssl::pubkey::fingerprint # derive a key fingerprint by hashing the DER public key — pin or compare keys
topic::linux::openssl::pubkey::from-cert  # `openssl x509 -in cert.pem -pubkey -noout`: extract the public key embedded in a certificate
topic::linux::openssl::pubkey::spki-pin   # `... -pubkey | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`: SPKI pin (HPKP/curl --pinnedpubkey)
```

---

### Certificate Signing Requests

```
topic::linux::openssl::csr::create        # `openssl req -new -key key.pem -out req.csr`: create a CSR from an existing private key
topic::linux::openssl::csr::create-with-key # `openssl req -newkey rsa:2048 -keyout key.pem -out req.csr`: generate key + CSR in one step
topic::linux::openssl::csr::subject       # `-subj "/C=US/ST=CA/O=Acme/CN=example.com"`: supply the subject DN non-interactively
topic::linux::openssl::csr::san           # add Subject Alternative Names via -addext "subjectAltName=DNS:example.com,DNS:www.example.com" (3.x) or a config section
topic::linux::openssl::csr::inspect       # `openssl req -in req.csr -text -noout -verify`: view CSR contents and check its self-signature
topic::linux::openssl::csr::no-encrypt-key # `-nodes` (1.1.1) / `-noenc` (3.x): do not encrypt the generated private key — common for servers
topic::linux::openssl::csr::config        # `-config openssl.cnf`: drive subject and extensions (incl. SAN) from a config file for reproducibility
topic::linux::openssl::csr::self-sign-from-req # `openssl x509 -req -in req.csr -signkey key.pem -out cert.pem`: turn a CSR into a self-signed cert
```

---

### X.509 Certificates

```
topic::linux::openssl::x509::selfsign     # `openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -noenc`: one-shot self-signed cert + key
topic::linux::openssl::x509::selfsign-san # add -addext "subjectAltName=DNS:localhost" — modern browsers/clients require SAN, not just CN
topic::linux::openssl::x509::days         # `-days N`: validity period; browsers cap public TLS certs at 398 days — automate renewal
topic::linux::openssl::x509::sign-csr     # `openssl x509 -req -in req.csr -CA ca.pem -CAkey ca.key -CAcreateserial -out cert.pem -days 365`: CA signs a CSR
topic::linux::openssl::x509::copy-extensions # `-extfile ext.cnf -extensions v3_req`: carry SAN/keyUsage into the signed cert (x509 -req drops CSR extensions by default)
topic::linux::openssl::x509::inspect      # `openssl x509 -in cert.pem -text -noout`: full human-readable certificate dump
topic::linux::openssl::x509::dates        # `openssl x509 -in cert.pem -noout -dates`: print notBefore / notAfter; -checkend N tests expiry within N seconds
topic::linux::openssl::x509::subject-issuer # `-noout -subject -issuer`: print just the subject and issuer DNs
topic::linux::openssl::x509::fingerprint  # `openssl x509 -in cert.pem -noout -fingerprint -sha256`: certificate fingerprint for pinning/comparison
topic::linux::openssl::x509::serial       # `-noout -serial`: print the certificate serial number
topic::linux::openssl::x509::purpose      # `-noout -purpose`: show what the cert is valid for (SSL server, client, CA, etc.)
topic::linux::openssl::x509::modulus-match # match key↔cert↔CSR by comparing `openssl x509/req/rsa -modulus | openssl md5` — must be identical
```

---

### Certificate Authority Workflow

```
topic::linux::openssl::ca::root-key       # generate the root CA private key (keep offline, strong passphrase, 4096-bit RSA or EC)
topic::linux::openssl::ca::root-cert      # `openssl req -x509 -new -key ca.key -days 3650 -out ca.pem`: long-lived self-signed root certificate
topic::linux::openssl::ca::serial         # `-CAcreateserial` creates ca.srl on first sign; each issued cert gets a unique serial — must be unique per CA
topic::linux::openssl::ca::sign-leaf      # sign a leaf CSR with the CA key/cert via `openssl x509 -req -CA -CAkey` (simple) or `openssl ca` (full database)
topic::linux::openssl::ca::ca-command     # `openssl ca -config ca.cnf -in req.csr -out cert.pem`: full CA with index.txt database, policy, serial tracking
topic::linux::openssl::ca::intermediate   # intermediate CA: root signs an intermediate (CA:TRUE, pathlen); intermediates sign leaves so the root stays offline
topic::linux::openssl::ca::basic-constraints # basicConstraints=CA:TRUE marks a cert as a CA; CA:FALSE for leaf certs — enforced during chain validation
topic::linux::openssl::ca::key-usage      # keyUsage / extendedKeyUsage: keyCertSign for CAs; serverAuth/clientAuth EKU for TLS leaf certs
topic::linux::openssl::ca::chain-file     # build a chain (fullchain): concatenate leaf + intermediate(s); root is supplied by the client's trust store
topic::linux::openssl::ca::crl            # `openssl ca -gencrl -out crl.pem`: generate a Certificate Revocation List from the CA database
topic::linux::openssl::ca::revoke         # `openssl ca -revoke cert.pem`: mark a cert revoked in index.txt before regenerating the CRL
```

---

### Inspecting Keys and Certificates

```
topic::linux::openssl::inspect::cert-text # `openssl x509 -text -noout`: decode a certificate; -noout omits re-printing the PEM block
topic::linux::openssl::inspect::csr-text  # `openssl req -text -noout`: decode a CSR
topic::linux::openssl::inspect::key-text  # `openssl pkey -text -noout`: decode a private/public key
topic::linux::openssl::inspect::pkcs12-info # `openssl pkcs12 -info -in bundle.p12 -noout`: list the contents of a PKCS#12 bundle
topic::linux::openssl::inspect::asn1parse # `openssl asn1parse -in file.pem`: dump the raw ASN.1 structure — last resort for malformed objects
topic::linux::openssl::inspect::remote-cert # `openssl s_client -connect host:443 </dev/null | openssl x509 -noout -text`: fetch and inspect a live server cert
topic::linux::openssl::inspect::chain-show # `openssl s_client -connect host:443 -showcerts`: print the full certificate chain the server presents
topic::linux::openssl::inspect::dates-only # `openssl x509 -noout -enddate`: just the expiry — handy for monitoring scripts
topic::linux::openssl::inspect::nameopt   # `-nameopt RFC2253` / `oneline`: control how DNs are formatted in output
```

---

### Format Conversion

```
topic::linux::openssl::convert::pem-to-der # `openssl x509 -in cert.pem -outform DER -out cert.der`: PEM → DER (binary)
topic::linux::openssl::convert::der-to-pem # `openssl x509 -inform DER -in cert.der -out cert.pem`: DER → PEM (text)
topic::linux::openssl::convert::key-pem-to-der # `openssl pkey -in key.pem -outform DER -out key.der`: convert key encoding PEM ↔ DER
topic::linux::openssl::convert::p12-export # `openssl pkcs12 -export -inkey key.pem -in cert.pem -certfile chain.pem -out bundle.p12`: bundle key+cert+chain into PKCS#12
topic::linux::openssl::convert::p12-extract-key # `openssl pkcs12 -in bundle.p12 -nocerts -out key.pem`: extract the private key from a .p12/.pfx
topic::linux::openssl::convert::p12-extract-cert # `openssl pkcs12 -in bundle.p12 -clcerts -nokeys -out cert.pem`: extract the client certificate only
topic::linux::openssl::convert::p12-legacy # 3.x: add `-legacy` to read old .p12 files using RC2/3DES (the legacy provider)
topic::linux::openssl::convert::pkcs7     # `openssl pkcs7 -print_certs -in chain.p7b -out chain.pem`: extract certs from a PKCS#7 (.p7b) bundle
topic::linux::openssl::convert::pkcs8     # `openssl pkcs8 -topk8 -in key.pem -out p8.pem`: convert traditional key to PKCS#8; -nocrypt to leave unencrypted
topic::linux::openssl::convert::rsa-to-pkcs1 # traditional (PKCS#1) `BEGIN RSA PRIVATE KEY` vs PKCS#8 `BEGIN PRIVATE KEY` — some tools require one specific form
topic::linux::openssl::convert::jks-note  # OpenSSL produces PKCS#12; convert to a Java JKS keystore with keytool -importkeystore (not an openssl subcommand)
```

---

### TLS Testing — s_client and s_server

```
topic::linux::openssl::sclient::connect   # `openssl s_client -connect host:443`: open a TLS connection and dump handshake details — the core debugging tool
topic::linux::openssl::sclient::servername # `-servername host`: send SNI; required for virtual-hosted servers to return the right cert
topic::linux::openssl::sclient::showcerts # `-showcerts`: print every certificate the server sends, in order (leaf → intermediates)
topic::linux::openssl::sclient::tls-version # `-tls1_2` / `-tls1_3`: force a protocol version to test what the server accepts or rejects
topic::linux::openssl::sclient::cipher    # `-cipher` (TLS1.2) / `-ciphersuites` (TLS1.3): test whether a specific cipher is negotiated
topic::linux::openssl::sclient::cafile    # `-CAfile ca.pem` / `-CApath dir`: verify the server chain against a specific trust anchor
topic::linux::openssl::sclient::verify    # read `Verify return code: 0 (ok)` in the output — non-zero signals a chain/expiry/hostname problem
topic::linux::openssl::sclient::verify-hostname # `-verify_hostname host`: fail if the cert is not valid for that hostname (SAN check)
topic::linux::openssl::sclient::starttls  # `-starttls smtp|imap|pop3|ftp|xmpp`: negotiate STARTTLS before the TLS handshake on protocol ports
topic::linux::openssl::sclient::client-cert # `-cert client.pem -key client.key`: present a client certificate for mTLS testing
topic::linux::openssl::sclient::close     # feed input via `</dev/null` or send `QUIT`; otherwise s_client stays open waiting for stdin
topic::linux::openssl::sclient::quiet     # `-quiet` / `-brief`: reduce noise; -brief summarizes the connection (3.x)
topic::linux::openssl::sclient::sni-mismatch # diagnose wrong-cert returns by adding -servername — missing SNI is a classic "got the default vhost cert" cause
topic::linux::openssl::sserver::run       # `openssl s_server -accept 4433 -cert cert.pem -key key.pem -www`: spin up a throwaway TLS server for testing
```

---

### Message Digests and HMAC

```
topic::linux::openssl::dgst::sha256       # `openssl dgst -sha256 file`: compute a SHA-256 hash; -sha1/-sha512/-md5 select other algorithms
topic::linux::openssl::dgst::pipe         # `echo -n data | openssl dgst -sha256`: hash from stdin in a pipeline
topic::linux::openssl::dgst::binary       # `-binary`: emit the raw digest bytes (e.g. before base64) instead of hex
topic::linux::openssl::dgst::hmac         # `openssl dgst -sha256 -hmac "key" file`: keyed HMAC for message authentication
topic::linux::openssl::dgst::sign         # `openssl dgst -sha256 -sign key.pem -out sig.bin file`: create a digital signature over a file
topic::linux::openssl::dgst::verify       # `openssl dgst -sha256 -verify pub.pem -signature sig.bin file`: verify a signature with the public key
topic::linux::openssl::dgst::list         # `openssl list -digest-algorithms`: enumerate available hash algorithms
topic::linux::openssl::dgst::md5-legacy   # MD5/SHA-1 are broken for security use; acceptable only for non-security checksums or legacy interop
```

---

### Symmetric Encryption

```
topic::linux::openssl::enc::encrypt       # `openssl enc -aes-256-cbc -salt -in plain -out cipher`: symmetric file encryption with a password
topic::linux::openssl::enc::decrypt       # `openssl enc -d -aes-256-cbc -in cipher -out plain`: decrypt; -d selects decrypt mode
topic::linux::openssl::enc::pbkdf2        # `-pbkdf2 -iter 100000`: derive the key with PBKDF2 instead of the weak legacy MD5 KDF — always use this
topic::linux::openssl::enc::base64        # `-a` / `-base64`: also Base64-encode/decode the output for text-safe transport
topic::linux::openssl::enc::pass-arg      # `-pass pass:secret` / `-pass file:pw.txt` / `-pass env:VAR`: supply the password non-interactively
topic::linux::openssl::enc::salt          # `-salt` (default in 3.x) randomizes output; the salt is stored in the `Salted__` header
topic::linux::openssl::enc::list-ciphers  # `openssl enc -ciphers` / `openssl list -cipher-algorithms`: list available symmetric ciphers
topic::linux::openssl::enc::gcm-caveat    # `openssl enc` does not handle AEAD tags well — prefer a real tool for AES-GCM; enc suits CBC/CTR file crypto
topic::linux::openssl::enc::interop-warning # `openssl enc` is an OpenSSL-specific container (Salted__ header); not a portable standard like CMS/age/gpg
```

---

### Public-Key Operations

```
topic::linux::openssl::pkeyutl::sign      # `openssl pkeyutl -sign -inkey key.pem -in hash.bin -out sig.bin`: low-level signing of a pre-computed digest
topic::linux::openssl::pkeyutl::verify    # `openssl pkeyutl -verify -pubin -inkey pub.pem -sigfile sig.bin -in hash.bin`: verify a raw signature
topic::linux::openssl::pkeyutl::encrypt   # `openssl pkeyutl -encrypt -pubin -inkey pub.pem -in data -out enc`: RSA public-key encryption (small payloads only)
topic::linux::openssl::pkeyutl::decrypt   # `openssl pkeyutl -decrypt -inkey key.pem -in enc -out data`: RSA private-key decryption
topic::linux::openssl::pkeyutl::derive    # `openssl pkeyutl -derive -inkey priv.pem -peerkey peer_pub.pem`: ECDH shared-secret derivation
topic::linux::openssl::pkeyutl::pad-oaep  # `-pkeyopt rsa_padding_mode:oaep`: use OAEP padding for RSA encryption — preferred over PKCS#1 v1.5
topic::linux::openssl::rsautl-legacy      # `openssl rsautl`: deprecated predecessor of pkeyutl; pkeyutl is the modern, algorithm-agnostic command
topic::linux::openssl::pubkey-size-limit  # RSA encrypts only data smaller than the key size minus padding — encrypt a symmetric key, not bulk data
```

---

### Randomness and Passwords

```
topic::linux::openssl::rand::hex          # `openssl rand -hex 32`: 32 random bytes as a hex string — tokens, secrets, salts
topic::linux::openssl::rand::base64       # `openssl rand -base64 24`: random bytes Base64-encoded — passwords/keys for config
topic::linux::openssl::rand::file         # `openssl rand -out random.bin 1024`: write raw random bytes to a file
topic::linux::openssl::passwd::hash       # `openssl passwd -6 'secret'`: generate a crypt(3) SHA-512 password hash for /etc/shadow or htpasswd-like use
topic::linux::openssl::passwd::apr1       # `openssl passwd -apr1`: Apache MD5 (htpasswd) hash format — legacy, avoid for new systems
topic::linux::openssl::prime              # `openssl prime -generate -bits 64`: generate a prime; `openssl prime <n>` tests primality
```

---

### Verification and Debugging

```
topic::linux::openssl::verify::chain      # `openssl verify -CAfile ca.pem cert.pem`: validate a cert against a trust anchor — reports the exact failure reason
topic::linux::openssl::verify::untrusted  # `-untrusted intermediate.pem`: supply intermediates so verify can build the full chain to the root
topic::linux::openssl::verify::purpose    # `-purpose sslserver`: verify the cert is valid for a specific use, not just well-formed
topic::linux::openssl::verify::errors     # common verify errors: "unable to get local issuer certificate" (missing intermediate), "certificate has expired", "self signed certificate"
topic::linux::openssl::verify::hostname-flag # `-verify_hostname host` / `-verify_ip`: check name binding during verification
topic::linux::openssl::debug::s-client-state # `openssl s_client -state -debug`: print handshake state machine and wire bytes — deep TLS debugging
topic::linux::openssl::debug::handshake-fail # read the alert in s_client output (e.g. "tlsv1 alert protocol version") to pinpoint version/cipher mismatch
topic::linux::openssl::debug::errno       # `openssl errstr 0x...`: decode a numeric OpenSSL error code into a human-readable string
topic::linux::openssl::debug::ocsp        # `openssl ocsp -issuer ca.pem -cert cert.pem -url http://ocsp...`: query revocation status via OCSP
topic::linux::openssl::debug::expiry-check # `openssl x509 -checkend 2592000 -noout -in cert.pem`: exit non-zero if the cert expires within 30 days — cron-friendly
```

---

### Configuration and Scripting

```
topic::linux::openssl::config::openssl-cnf # openssl.cnf: config file driving req (DN, extensions), ca (database, policy); located via OPENSSLDIR or -config
topic::linux::openssl::config::req-section # [req] / [req_distinguished_name] / [v3_req] sections define default subject fields and extensions for CSRs
topic::linux::openssl::config::san-section # [alt_names] section + subjectAltName=@alt_names: the config-file way to attach multiple SANs
topic::linux::openssl::config::ca-section # [ca] / [CA_default]: database (index.txt), serial, new_certs_dir, default_days, policy for the `openssl ca` command
topic::linux::openssl::config::env-override # `OPENSSL_CONF=/path/to/cnf openssl req ...`: point at a custom config without -config on every call
topic::linux::openssl::script::noninteractive # combine -subj, -addext, -noenc, -passin/-passout to run req/x509 with zero prompts in CI
topic::linux::openssl::script::passin-passout # `-passin pass:..|env:VAR|file:..` and `-passout ...`: feed in/out passphrases for automated key handling
topic::linux::openssl::script::heredoc-cnf # generate a throwaway openssl.cnf via heredoc for reproducible cert generation in scripts
topic::linux::openssl::script::monitor-expiry # loop certs through `x509 -checkend` or `-enddate` to alert on upcoming expiry
```

---

## Structured Data

`jq` and `yq` have their own full sections below; this section keeps the
column-data tools.

```
topic::linux::miller::what                # mlr — awk for CSV/TSV/JSON with named fields: mlr --csv cut -f user,ip then filter/sort/stats
topic::linux::miller::verbs               # cut, filter, sort, stats1 -a mean,sum -f value -g group, join — chainable with then
topic::linux::miller::formats             # --icsv --ojson etc. — convert between CSV/TSV/JSON/pprint while transforming; header-aware
topic::linux::csvkit::tools               # csvlook (pretty table), csvcut -c cols, csvstat, csvgrep, csvjoin, in2csv (xlsx/json→csv)
topic::linux::csvkit::csvsql              # csvsql --query 'select ... from file' — run SQL over CSV files; python-based, slower than mlr on big data
```

---

## jq

The jq language in full: access, types, composition, conditionals,
operators, strings and format strings, array/object built-ins, path
expressions, variables, reduce/foreach, error handling, functions, and
CLI flags.

### Core Concepts and the Identity Filter

```
topic::linux::jq::concepts::what-is       # jq: lightweight, portable command-line JSON processor; filters JSON input; outputs JSON by default
topic::linux::jq::concepts::filter        # filter: a jq program; transforms the input value and produces zero or more output values
topic::linux::jq::concepts::identity      # . (identity): returns its input unchanged; the simplest filter; also used to pretty-print JSON
topic::linux::jq::concepts::input-output  # input: one or more JSON values read from stdin or files; output: sequence of JSON values written to stdout
topic::linux::jq::concepts::streaming     # streaming model: jq reads a stream of JSON values; each becomes the input to the filter in turn
topic::linux::jq::concepts::null-input    # null input (-n flag): use when filter generates its own values; no stdin required; starts with null as input
topic::linux::jq::concepts::recursive-descent # .. (recursive descent): produces every value reachable from the input; depth-first traversal of nested JSON
```

---

### Field and Index Access

```
topic::linux::jq::access::object-field    # .foo or .["foo"]: access a field of an object; returns null if field absent (not an error)
topic::linux::jq::access::optional-field  # .foo?: suppress errors if input is not an object; return empty (no output) instead of an error
topic::linux::jq::access::array-index     # .[n]: nth element of an array; 0-based; negative index counts from end (.-1 = last)
topic::linux::jq::access::array-slice     # .[m:n]: slice array from index m (inclusive) to n (exclusive); also works on strings
topic::linux::jq::access::array-iterator  # .[]: iterate all elements of an array or all values of an object; produces multiple outputs
topic::linux::jq::access::chaining        # chaining: .a.b.c = .a | .b | .c; access deeply nested fields via dot chains
topic::linux::jq::access::string-index    # .[m:n] on strings: slice by character position; same semantics as array slice
topic::linux::jq::access::computed-key    # .["key"] with variable: access field whose name is dynamic, e.g. .[$key]; required for non-identifier keys
```

---

### Types and Values

```
topic::linux::jq::types::null             # null: the absent value; distinct from missing key; typeof null = "null"; false and null are the only falsy values
topic::linux::jq::types::boolean          # boolean: true, false; only false and null are falsy in conditionals
topic::linux::jq::types::number           # number: IEEE 754 double; integer and float; no distinction in jq type system
topic::linux::jq::types::string           # string: UTF-8; created with double quotes; escape sequences \n \t \\ \" \u####
topic::linux::jq::types::array            # array: ordered sequence; created with []; can contain mixed types
topic::linux::jq::types::object           # object: unordered key-value map; created with {}; keys must be strings
topic::linux::jq::types::type-function    # type: returns the type name as a string — "null", "boolean", "number", "string", "array", "object"
topic::linux::jq::types::type-predicates  # scalars, arrays, objects, iterables, values, nulls: built-in filter predicates; e.g., arrays selects only array inputs
topic::linux::jq::types::nan-infinite     # nan, isinfinite, isnan, isnormal, infinite: IEEE 754 special value detection; nan != nan
topic::linux::jq::types::literals         # literal construction: null, true, false, 42, 3.14, "string", [], {}; used in filter expressions
```

---

### Pipe, Comma, and Output

```
topic::linux::jq::compose::pipe           # | (pipe): passes each output of the left filter as input to the right filter; fundamental composition operator
topic::linux::jq::compose::comma          # , (comma): runs both filters on the same input; concatenates their outputs; e.g., .a, .b outputs both values
topic::linux::jq::compose::parentheses    # (): grouping; controls precedence; e.g., (.a, .b) | .c vs .a, (.b | .c)
topic::linux::jq::compose::array-constructor # [f]: collects all outputs of filter f into a single array; e.g., [.[] | select(.x > 0)]
topic::linux::jq::compose::object-constructor # {key: value}: construct a new object; {a, b} = {a: .a, b: .b}; keys can be computed with parentheses
topic::linux::jq::compose::object-key-expr # {("k"): v}: parenthesize key to use an expression as the key name; e.g., {(.name): .value}
topic::linux::jq::compose::empty          # empty: produces no output; useful in conditionals to suppress a branch; not null, but absence of output
```

---

### Conditionals and the Alternative Operator

```
topic::linux::jq::cond::if-then-else      # if A then B else C end: evaluates B if A is truthy (anything except false/null); evaluates C otherwise
topic::linux::jq::cond::if-elif           # if A then B elif C then D else E end: multi-branch conditional; jq supports elif chaining
topic::linux::jq::cond::if-no-else        # if A then B end: equivalent to if A then B else . end; no-else passes input unchanged in false branch
topic::linux::jq::cond::alternative       # // (alternative operator): A // B returns A if A is not false/null; otherwise returns B; like SQL COALESCE
topic::linux::jq::cond::alternative-vs-default # // vs default: // short-circuits on first non-false-or-null value; useful for null-coalescence on missing fields
topic::linux::jq::cond::not               # not: logical negation; true | not = false; also inverts null and false (both truthy after not)
topic::linux::jq::cond::and-or            # and, or: boolean; short-circuit; and/or with non-boolean values: false/null = false, everything else = true
```

---

### Comparison and Boolean Operators

```
topic::linux::jq::compare::equality       # ==, !=: structural equality; compares type and value recursively; 1 == 1.0 is true; "1" == 1 is false
topic::linux::jq::compare::ordering       # <, >, <=, >=: numeric comparison for numbers; lexicographic for strings; arrays/objects compared element-by-element
topic::linux::jq::compare::type-ordering  # type ordering for comparison: null < false < true < numbers < strings < arrays < objects
topic::linux::jq::compare::contains       # contains(val): true if input contains val as a structural subset; arrays contain if all elements matched
topic::linux::jq::compare::inside         # inside(val): the inverse of contains; .a | inside(.b) = .b | contains(.a)
topic::linux::jq::compare::has-object     # has("key"): true if the object has the named field (even if value is null)
topic::linux::jq::compare::has-array      # has(n): true if array has an element at index n (length > n)
topic::linux::jq::compare::in-operator    # in(obj): .key | in(obj) = obj | has("key"); test membership in object keys or array indices
```

---

### Arithmetic and Math Functions

```
topic::linux::jq::math::add               # +: number addition; string concatenation; array/object merge; null + x = x
topic::linux::jq::math::subtract          # -: numeric subtraction; array subtraction (remove matching elements from left)
topic::linux::jq::math::multiply          # *: numeric; string repetition ("x" * 3 = "xxx"); object merge (deep merge with null on conflict)
topic::linux::jq::math::divide            # /: numeric; string split ("a,b,c" / "," = ["a","b","c"]); division by zero = error
topic::linux::jq::math::modulo            # %: numeric modulo; same sign as dividend
topic::linux::jq::math::length            # length: string length in codepoints; array/object element count; null length = 0; number |.|
topic::linux::jq::math::utf8bytelength    # utf8bytelength: byte count of a string in UTF-8 encoding; distinct from length for multibyte chars
topic::linux::jq::math::floor-ceil-round  # floor, ceil, round: number rounding; return float; e.g., 3.7 | floor = 3
topic::linux::jq::math::fabs              # fabs: absolute value of a float; equivalent to if . < 0 then -. else . end for numbers
topic::linux::jq::math::sqrt-pow          # sqrt, pow(x;y): square root and exponentiation; note semicolon separator for two-arg built-ins
topic::linux::jq::math::log-exp           # log, exp, log2, exp2, exp10, log10: logarithm and exponential functions
topic::linux::jq::math::trig              # sin, cos, tan, asin, acos, atan, atan(y;x): trigonometric functions; inputs in radians
topic::linux::jq::math::significand       # significand, exponent, ldexp, frexp, modf, scalb: IEEE 754 component extraction; rare but available
```

---

### String Operations

```
topic::linux::jq::string::interpolation   # "\(expr)": string interpolation; embed any jq expression inside a string literal
topic::linux::jq::string::split           # split("delim"): split string into array by delimiter; "a,b" | split(",") = ["a","b"]
topic::linux::jq::string::join            # join("delim"): join array of strings with separator; ["a","b"] | join(",") = "a,b"
topic::linux::jq::string::ltrimstr        # ltrimstr("prefix"): remove prefix if present; no-op if string does not start with prefix
topic::linux::jq::string::rtrimstr        # rtrimstr("suffix"): remove suffix if present; no-op if string does not end with suffix
topic::linux::jq::string::startswith      # startswith("prefix"): boolean; true if string starts with the given prefix
topic::linux::jq::string::endswith        # endswith("suffix"): boolean; true if string ends with the given suffix
topic::linux::jq::string::ascii           # ascii_downcase, ascii_upcase: convert string to lower/upper case for ASCII characters only
topic::linux::jq::string::test            # test("regex"): true if string matches the ONIG regex pattern; also test("regex"; "flags")
topic::linux::jq::string::match           # match("regex"): returns object with offset, length, string, captures fields for first match
topic::linux::jq::string::capture         # capture("regex with (?<name>…)"): returns object with named captures as fields
topic::linux::jq::string::scan            # scan("regex"): emits all non-overlapping matches as strings; or arrays for groups
topic::linux::jq::string::sub-gsub        # sub("re"; tostr), gsub("re"; tostr): replace first/all regex matches; tostr can use captures
topic::linux::jq::string::explode-implode # explode: string → array of Unicode codepoints; implode: reverse; useful for character manipulation
topic::linux::jq::string::tostring-tojson # tostring: converts value to string (objects/arrays → JSON text); tojson: always produces JSON string
topic::linux::jq::string::fromjson        # fromjson: parse a JSON string into a value; opposite of tojson; "\"hello\"" | fromjson = "hello"
topic::linux::jq::string::tonumber        # tonumber: converts a string to a number; "3.14" | tonumber = 3.14
```

---

### Format Strings

```
topic::linux::jq::format::concept         # format strings: @format applied to a filter; converts value to a specific text encoding
topic::linux::jq::format::text            # @text: identity for strings; the default; equivalent to tostring
topic::linux::jq::format::json            # @json: convert value to a JSON string (compact); same as tojson
topic::linux::jq::format::html            # @html: HTML entity encoding; < → &lt;, & → &amp;, etc.; prevents XSS in templates
topic::linux::jq::format::uri             # @uri: percent-encode a string for use in URLs; space → %20; does not encode unreserved chars
topic::linux::jq::format::csv             # @csv: format an array as a CSV row; strings quoted; commas escaped; no trailing newline
topic::linux::jq::format::tsv             # @tsv: format an array as a TSV row; strings with \t \n \r \\ escaped
topic::linux::jq::format::base64          # @base64: base64-encode a string; padding included; useful for embedding binary in JSON
topic::linux::jq::format::base64d         # @base64d: base64-decode a string back to original; may produce non-UTF-8 bytes
topic::linux::jq::format::sh              # @sh: shell-quote a string or array for safe embedding in shell commands; wraps with single quotes
topic::linux::jq::format::interpolation   # format in interpolation: "@html "\(.name)"" applies @html inside a string interpolation
```

---

### Array Operations

```
topic::linux::jq::array::map              # map(f): apply filter f to each element; equivalent to [.[] | f]
topic::linux::jq::array::map-values       # map_values(f): apply f to each value; preserves object structure when input is an object
topic::linux::jq::array::select           # select(f): output the input unchanged if f is truthy; emit nothing (empty) otherwise
topic::linux::jq::array::add              # add: sum all elements; string concat for strings; array concat for arrays; null for empty array
topic::linux::jq::array::any-all          # any(f), all(f): true if any/all elements satisfy f; any(.[] > 0) or any(.[]; . > 0)
topic::linux::jq::array::any-all-two      # any(gen; cond), all(gen; cond): generator + condition form; more general than single-arg versions
topic::linux::jq::array::flatten          # flatten: recursively flatten nested arrays; flatten(depth) limits flattening depth
topic::linux::jq::array::range            # range(n), range(from;to), range(from;to;step): emit integers; used with map or reduce
topic::linux::jq::array::sort             # sort: sort array of same-type values; uses jq type ordering; stable sort
topic::linux::jq::array::sort-by          # sort_by(f): sort by the value of filter f per element; e.g., sort_by(.age)
topic::linux::jq::array::group-by         # group_by(f): group elements with same f value into sub-arrays; input must be sorted first
topic::linux::jq::array::unique           # unique: remove duplicate values; sorted output; uses structural equality
topic::linux::jq::array::unique-by        # unique_by(f): keep one element per distinct f value; first occurrence wins after sort
topic::linux::jq::array::reverse          # reverse: reverse order of array elements
topic::linux::jq::array::first-last       # first(f), last(f): emit only first/last output of generator f; e.g., first(range(10))
topic::linux::jq::array::nth              # nth(n; f): emit the nth output (0-based) of generator f; skips earlier outputs efficiently
topic::linux::jq::array::limit            # limit(n; f): emit at most n outputs from generator f; stops generating after n
topic::linux::jq::array::until            # until(cond; update): apply update repeatedly until condition is satisfied; returns final value
topic::linux::jq::array::while            # while(cond; update): emit intermediate values while condition holds; like unfold
topic::linux::jq::array::repeat           # repeat(f): emit f applied infinitely; use with limit or until to stop
topic::linux::jq::array::recurse          # recurse(f): apply f repeatedly until no more outputs; recurse(.children[]?) for tree traversal
topic::linux::jq::array::indices          # indices("str") / indices(arr): all positions where needle appears in haystack
topic::linux::jq::array::inside-contains  # (see comparison section) contains and inside for array membership testing
topic::linux::jq::array::transpose        # transpose: [[1,2],[3,4]] → [[1,3],[2,4]]; matrix transposition
topic::linux::jq::array::combinations     # combinations, combinations(n): Cartesian product of an array of arrays; all n-length combinations
```

---

### Object Operations

```
topic::linux::jq::object::keys            # keys: sorted array of object keys; keys_unsorted: insertion-order keys
topic::linux::jq::object::values          # values: array of object values in key-sorted order; parallel to keys
topic::linux::jq::object::has             # has("key"): true if key exists in the object (even if value is null)
topic::linux::jq::object::to-entries      # to_entries: [{key:"k", value:v},...] — convert object to array of entry objects
topic::linux::jq::object::from-entries    # from_entries: inverse of to_entries; also accepts {name, value} or {key, value} format
topic::linux::jq::object::with-entries    # with_entries(f): apply f to each entry object (to_entries | map(f) | from_entries); transform keys/values
topic::linux::jq::object::del             # del(path): delete a field or array element at the given path expression
topic::linux::jq::object::merge           # + for objects: shallow merge; right object wins on key conflict; use * for recursive merge
topic::linux::jq::object::deep-merge      # * for objects: recursive (deep) merge; nested objects merged recursively; null on right removes field
topic::linux::jq::object::getpath         # getpath(["a","b"]): get value at a path given as an array of keys; equivalent to .a.b
topic::linux::jq::object::setpath         # setpath(["a","b"]; val): set value at a path; creates intermediate objects if needed
topic::linux::jq::object::delpaths        # delpaths([[…],[…]]): delete multiple paths at once
topic::linux::jq::object::leaf-paths      # leaf_paths: all paths to leaf (scalar) values; useful for flattening inspection
topic::linux::jq::object::to-path         # path(expr): returns path expression as array; e.g., path(.a.b) = ["a","b"]
```

---

### Path Expressions

```
topic::linux::jq::paths::concept          # paths: jq has a path model separate from value access; paths are arrays of keys/indices
topic::linux::jq::paths::path-function    # path(expr): returns the path to values matched by expr as an array; e.g., path(..| numbers)
topic::linux::jq::paths::paths-filter     # paths: emit all paths in the input; paths(f) emits paths where the value satisfies f
topic::linux::jq::paths::getpath-setpath  # getpath / setpath / delpaths: operate on explicit path arrays; composable with path()
topic::linux::jq::paths::leaf-paths       # leaf_paths: shorthand for paths(scalars); all paths to non-structural values
topic::linux::jq::paths::update           # |= (update): .a |= .+1 — update value at path in-place; returns modified root
topic::linux::jq::paths::update-alt       # //= (alternative update): .a //= "default" — set .a to "default" if .a is false/null
topic::linux::jq::paths::complex-update   # (.a,.b) |= f: update multiple paths at once with the same expression
```

---

### Variables and Bindings

```
topic::linux::jq::vars::as-binding        # expr as $var | body: bind the output of expr to $var; $var usable in body
topic::linux::jq::vars::multiple-outputs  # expr as $var generates one binding per output of expr; body runs for each binding
topic::linux::jq::vars::destructuring     # . as {a: $a, b: $b} | …: destructure object or array into named variables
topic::linux::jq::vars::array-destruct    # . as [$a, $b] | …: destructure first two array elements; rest ignored
topic::linux::jq::vars::scope             # scope: $var is visible in the body after the | but not before; no mutation — new binding per value
topic::linux::jq::vars::label-break       # label $out | … break $out …: early exit from a generator; stops emitting values
topic::linux::jq::vars::env               # $ENV: object of all environment variables; $ENV.HOME; env: same but as a filter
```

---

### Reduce and Foreach

```
topic::linux::jq::reduce::reduce          # reduce gen as $var (init; update): fold generator outputs into a single value; accumulate with update
topic::linux::jq::reduce::example         # reduce example: reduce .[] as $x (0; . + $x) sums an array; equivalent to add
topic::linux::jq::reduce::foreach         # foreach gen as $var (init; update): like reduce but emits intermediate accumulator values
topic::linux::jq::reduce::foreach-extract # foreach gen as $var (init; update; extract): apply extract to accumulator before emitting
topic::linux::jq::reduce::vs-map          # reduce vs map: use reduce when you need to accumulate state; use map when transforming independently
```

---

### Try-Catch and Error Handling

```
topic::linux::jq::error::try-catch        # try f catch handler: run f; if f raises an error, run handler with error message as input
topic::linux::jq::error::try-only         # try f: suppress errors from f; emit outputs of f on success; nothing on error
topic::linux::jq::error::question         # f?: suppress all errors from f; equivalent to try f; propagates no outputs on error
topic::linux::jq::error::error            # error: raise an error with current input as the message; or error("msg") with explicit message
topic::linux::jq::error::error-message    # error handling: errors carry a string message; catch handler receives the message string
topic::linux::jq::error::halt             # halt: exit jq immediately with exit code 5; halt_with(n) exits with code n
topic::linux::jq::error::stderr           # debug: emit input to stderr with an optional label; also stderr filter forwards to stderr
topic::linux::jq::error::optional-path    # .foo?: suppress errors when .foo access fails (not an object); combine with // for safe access
```

---

### User-Defined Functions

```
topic::linux::jq::functions::def          # def name: body; — define a zero-argument function; usable after definition
topic::linux::jq::functions::args         # def name(arg): body; — one argument; arg is a filter (thunk), not a value; call with name(f)
topic::linux::jq::functions::semicolons   # multiple args: def name(a; b): body; — semicolons separate parameters; e.g., pow(x; y)
topic::linux::jq::functions::recursive    # def name: …def name…; — recursive self-reference; jq supports recursion via def
topic::linux::jq::functions::tail-call    # tail call optimization: jq optimizes self-recursive calls in tail position; avoids stack overflow
topic::linux::jq::functions::local        # local functions: def inside def; visible only in enclosing body; organize complex logic
topic::linux::jq::functions::library      # --from-file (-f): load a jq program from a file; enables function libraries across scripts
topic::linux::jq::functions::module       # module system: import "path" as name; include "path"; separate reusable jq modules
```

---

### CLI Flags and Invocation

```
topic::linux::jq::cli::raw-output         # -r, --raw-output: output strings without JSON quoting; prints content of strings directly
topic::linux::jq::cli::compact            # -c, --compact-output: output compact JSON (no pretty-printing); one value per line
topic::linux::jq::cli::null-input         # -n, --null-input: do not read input; start with null; use when filter generates its own data
topic::linux::jq::cli::slurp              # -s, --slurp: read all inputs into one array; entire stdin becomes a single JSON array
topic::linux::jq::cli::raw-input          # -R, --raw-input: read each line as a string; combine with -s to read all lines as array
topic::linux::jq::cli::exit-status        # -e, --exit-status: exit 1 if last output is false or null; exit 5 if no output; useful in scripts
topic::linux::jq::cli::join-output        # -j, --join-output: no newline between outputs; like -r without trailing newline
topic::linux::jq::cli::arg                # --arg name value: bind a shell string as $name variable in the filter
topic::linux::jq::cli::argjson            # --argjson name json: parse a JSON string and bind as $name; use for numbers, booleans, arrays
topic::linux::jq::cli::slurpfile          # --slurpfile name file: slurp a JSON file into $name as an array; for lookup tables
topic::linux::jq::cli::rawfile            # --rawfile name file: read raw file content as a string into $name; e.g., templates
topic::linux::jq::cli::args               # --args, --jsonargs: pass remaining shell arguments as $ARGS.positional array values
topic::linux::jq::cli::indent             # --indent n: set indentation (1–7 spaces); --tab: use tabs for indentation
topic::linux::jq::cli::from-file          # -f file, --from-file: read jq filter from a file instead of argument; for complex programs
topic::linux::jq::cli::multiple-files     # jq filter file1 file2: process multiple JSON files sequentially with the same filter
topic::linux::jq::cli::stream-flag        # --stream: parse in streaming mode; emits path-value pairs [path, value]; for large files
```

### Shell Recipes

```
topic::linux::jq::recipe                  # leaves: ::recipe::extract-token (-r .access_token), ::recipe::to-table (-r '.[]|[.a,.b]|@tsv'), ::recipe::merge (* operator), ::recipe::keys-lengths
```

---

## yq

yq v4 (mikefarah, Go): the jq-like expression language over
YAML/JSON/XML/CSV/TOML, update operators, YAML-specific features
(anchors, comments, tags), multi-document work, environment
integration, and CI/CD patterns.

### Core Concepts and Identity

```
topic::linux::yq::concepts::what-is       # yq: portable Go CLI tool for YAML, JSON, XML, CSV, TOML; expression language similar to jq
topic::linux::yq::concepts::identity      # . (identity): returns input unchanged; pretty-prints YAML by default
topic::linux::yq::concepts::expression    # expression: a yq program that transforms input to output; passed as first argument
topic::linux::yq::concepts::pipe          # | (pipe): chain expressions; output of left becomes input of right; same semantics as jq
topic::linux::yq::concepts::comma         # , (comma): evaluate two expressions on the same input; concatenate outputs
topic::linux::yq::concepts::streaming     # streaming model: each YAML document in the input is processed by the expression
topic::linux::yq::concepts::null-input    # null-input (-n): no file input; expression generates output; useful for constructing YAML
topic::linux::yq::concepts::v4-vs-v3      # v3 → v4 breaking changes: v4 uses = not | for assignment; -i for in-place; --prettyPrint; select syntax changed
```

---

### Path Expressions and Field Access

```
topic::linux::yq::paths::field            # .foo: access named field; returns null if absent (not an error)
topic::linux::yq::paths::nested           # .foo.bar.baz: chained field access; equivalent to .foo | .bar | .baz
topic::linux::yq::paths::bracket          # .["key"]: bracket notation; required for keys with special characters or spaces
topic::linux::yq::paths::array-index      # .[n]: nth element; 0-based; negative index counts from end (.-1 = last)
topic::linux::yq::paths::array-slice      # .[m:n]: array slice from m (inclusive) to n (exclusive)
topic::linux::yq::paths::array-iterator   # .[]: iterate all array elements or all object values; produces multiple outputs
topic::linux::yq::paths::wildcard         # .foo.* or .[*]: wildcard; all values at one level; useful for nested object traversal
topic::linux::yq::paths::recursive        # .. (recursive descent): all descendants; e.g., .. | select(type == "!!str") to find all strings
topic::linux::yq::paths::deep-wildcard    # .** : deep wildcard; equivalent to recurse; traverses entire tree
topic::linux::yq::paths::path-operator    # path(expr): returns path as array; e.g., path(.a.b) = ["a","b"]
topic::linux::yq::paths::paths            # paths: emit all paths in input; paths(condition) filtered paths
```

---

### Reading and Querying

```
topic::linux::yq::read::select            # select(cond): emit input if condition is truthy; empty output otherwise; like jq select
topic::linux::yq::read::has               # has("key"): true if key exists in object; has(n) true if array has index n
topic::linux::yq::read::type              # type: returns YAML type string — "!!map", "!!seq", "!!str", "!!int", "!!float", "!!bool", "!!null"
topic::linux::yq::read::length            # length: string codepoint count; array/object size; 0 for null
topic::linux::yq::read::keys              # keys: sorted array of object keys; keys_unsorted: insertion-order keys
topic::linux::yq::read::values            # values: array of object values; parallel to keys
topic::linux::yq::read::to-entries        # to_entries: [{key:"k",value:v},...]; from_entries: reverse; with_entries(f): transform pairs
topic::linux::yq::read::contains          # contains(val): structural subset check; recursive match; same semantics as jq
topic::linux::yq::read::any-all           # any(condition), all(condition): test if any/all elements satisfy condition
topic::linux::yq::read::document-index    # document_index (di): current document's 0-based index in a multi-document stream
topic::linux::yq::read::filename          # filename (fi): name of the file currently being processed; useful in multi-file expressions
topic::linux::yq::read::tag               # tag: returns the YAML type tag of the current node (e.g., "!!str", "!!int", custom "!foo")
```

---

### Update Operators

```
topic::linux::yq::update::assign          # = (assignment): .foo = "value" — set a field to a new value; does not use input value
topic::linux::yq::update::update          # |= (update): .foo |= . + " suffix" — transform existing value; . refers to current value
topic::linux::yq::update::add-assign      # += (add-assign): .count += 1; .list += ["item"]; shorthand for .x |= . + rhs
topic::linux::yq::update::sub-assign      # -= (subtract-assign): .count -= 1; removes matching elements from arrays
topic::linux::yq::update::mul-assign      # *= (multiply-assign): .factor *= 2; deep-merge shorthand when used with objects
topic::linux::yq::update::div-assign      # /= (divide-assign): .ratio /= 4; numeric division in place
topic::linux::yq::update::alternative-assign # //= (alternative assign): .foo //= "default" — set only if .foo is null or false
topic::linux::yq::update::del             # del(.foo): delete a field or array element; del(.foo, .bar) to delete multiple paths
topic::linux::yq::update::with            # with(.path; expr): apply expr in the context of .path; cleaner than complex |= for sub-trees
topic::linux::yq::update::select-update   # select + update: .[] | select(.name == "x") | .enabled = true — conditional in-place update
```

---

### Comparison and Boolean Operators

```
topic::linux::yq::compare::equality       # ==, !=: structural equality; type-aware; "1" != 1 in YAML strict mode
topic::linux::yq::compare::ordering       # <, >, <=, >=: numeric and string comparison; same type ordering as jq
topic::linux::yq::compare::not            # not: boolean negation; false | not = true; null | not = true
topic::linux::yq::compare::and-or         # and, or: boolean; any non-false/non-null = true; short-circuit evaluation
topic::linux::yq::compare::alternative    # // (alternative operator): returns left if not false/null; else right; null-coalescence
```

---

### String and Format Operators

```
topic::linux::yq::string::interpolation   # "prefix \(.field) suffix": string interpolation; embed any expression inside a string
topic::linux::yq::string::split           # split("delim"): split string into array; "a,b" | split(",") = ["a","b"]
topic::linux::yq::string::join            # join("delim"): join array of strings; ["a","b"] | join(",") = "a,b"
topic::linux::yq::string::trim            # ltrimstr("prefix"), rtrimstr("suffix"): remove prefix/suffix if present; no-op otherwise
topic::linux::yq::string::startswith-endswith # startswith("pre"), endswith("suf"): boolean string boundary checks
topic::linux::yq::string::test            # test("regex"): true if string matches POSIX/Go regex; case-sensitive by default
topic::linux::yq::string::match           # match("regex"): returns {offset, length, string, captures} for first match; like jq
topic::linux::yq::string::sub-gsub        # sub("re";"replacement"), gsub("re";"replacement"): replace first/all matches
topic::linux::yq::string::ascii           # ascii_downcase, ascii_upcase: ASCII case conversion
topic::linux::yq::string::tostring        # tostring: convert value to string; numbers/bools become their string representations
topic::linux::yq::string::tojson          # tojson: convert to compact JSON string (not YAML); use with -o json for full conversion
topic::linux::yq::string::format-base64   # @base64: base64-encode a string; @base64d: decode; useful for Kubernetes secrets
topic::linux::yq::string::format-uri      # @uri: percent-encode for URL embedding
topic::linux::yq::string::format-sh       # @sh: shell-quote a string for safe use in shell scripts
topic::linux::yq::string::format-csv      # @csv, @tsv: format an array as a CSV or TSV row; same semantics as jq
topic::linux::yq::string::envsubst        # envsubst: substitute environment variable references in a string; like shell envsubst
```

---

### Array and Object Operations

```
topic::linux::yq::array::map              # map(f): apply f to each element; equivalent to [.[] | f]; returns array
topic::linux::yq::array::map-values       # map_values(f): apply f to each value; preserves structure for objects
topic::linux::yq::array::sort             # sort: sort array of scalars; stable sort; uses type ordering
topic::linux::yq::array::sort-by          # sort_by(f): sort by key expression; e.g., sort_by(.name) or sort_by(.priority) reverse
topic::linux::yq::array::reverse          # reverse: reverse array element order
topic::linux::yq::array::unique           # unique: remove duplicates; sorted output; structural equality
topic::linux::yq::array::unique-by        # unique_by(f): keep first element per distinct f value
topic::linux::yq::array::group-by         # group_by(f): group into sub-arrays by f value; e.g., group_by(.env) for environment grouping
topic::linux::yq::array::flatten          # flatten: recursively flatten nested arrays; flatten(depth) limits depth
topic::linux::yq::array::add              # add: sum numbers; concatenate strings, arrays; merge objects; null for empty
topic::linux::yq::array::select           # .[] | select(cond): filter array elements by condition; most common pattern
topic::linux::yq::array::any-all-gen      # any(gen; cond), all(gen; cond): generator + condition form; more general
topic::linux::yq::array::reduce           # reduce .[] as $x (init; update): fold accumulation; rarely needed but available
topic::linux::yq::array::indices          # indices("needle"): all positions where needle appears; or indices([array])
topic::linux::yq::array::contains-array   # contains([elem]): true if all elements of rhs appear in lhs array
topic::linux::yq::object::del             # del(.key): delete field; also works on array element del(.[n])
topic::linux::yq::object::merge           # * (merge): shallow merge two objects; right wins on conflict; also merges arrays by index
topic::linux::yq::object::deep-merge      # *+ (deep merge / mergeDeep): recursively merge nested objects; right wins on scalar conflict
topic::linux::yq::object::merge-append    # *+ with arrays: arrays appended; use ** for append rather than index replacement
```

---

### YAML-Specific Features

```
topic::linux::yq::yaml::anchor            # anchor: &name — name a node for later reference; yq reads and preserves anchors
topic::linux::yq::yaml::alias             # alias: *name — reference a previously anchored node; resolved at parse time by default
topic::linux::yq::yaml::explode           # explode(.): expand all aliases in-place; resolve anchors to their values; removes alias nodes
topic::linux::yq::yaml::anchor-set        # .foo anchor = "name": programmatically set an anchor on a node
topic::linux::yq::yaml::alias-set         # .foo alias = "anchorName": create an alias to a named anchor
topic::linux::yq::yaml::merge-key         # YAML merge key <<: *anchor; yq reads merge keys; explode needed to resolve them in output
topic::linux::yq::yaml::tag               # tag: get/set the YAML type tag; e.g., .foo tag = "!!str" forces string interpretation
topic::linux::yq::yaml::comment-head      # ... comments="head": access leading comment on a node; comment preservation
topic::linux::yq::yaml::comment-line      # ... comments="line": inline comment (to the right of the value)
topic::linux::yq::yaml::comment-foot      # ... comments="foot": trailing comment below a node
topic::linux::yq::yaml::comment-style     # comment operators: .foo head_comment = "# text"; preserves comments in output by default
topic::linux::yq::yaml::null-types        # null representations: null, ~, and empty value are all YAML nulls; yq normalizes to null
topic::linux::yq::yaml::bool-types        # boolean representations: true/false/yes/no/on/off; yq normalizes to true/false in output
topic::linux::yq::yaml::block-flow        # block vs flow style: yq -P forces block; -o json forces flow (JSON); style preserved by default
topic::linux::yq::yaml::multi-doc-separator # --- (document separator): each --- starts a new document in the stream
```

---

### Multi-Document and File Operations

```
topic::linux::yq::multidoc::multi-doc     # multi-document YAML: yq processes each document in sequence; expression applied to each
topic::linux::yq::multidoc::split-doc     # splitDoc: emit each document as a separate value; allows per-document operations
topic::linux::yq::multidoc::select-doc    # select(document_index == n): process only the nth document; 0-based
topic::linux::yq::multidoc::first-last    # .documents[0]: access specific document in a multi-doc; use with document_index
topic::linux::yq::multidoc::multiple-files # yq expr f1.yaml f2.yaml: process multiple files; filename filter applies per file
topic::linux::yq::multidoc::load          # load("path.yaml"): load another YAML file and use it in the expression; relative to CWD
topic::linux::yq::multidoc::save-split    # --split-exp '.name': write each output document to a separate file named by the expression
topic::linux::yq::multidoc::front-matter  # --front-matter=extract or process: handle YAML front matter in Markdown/Hugo files
```

---

### Environment Variables and Loading

```
topic::linux::yq::env::env-function       # env(VAR_NAME): read environment variable; returns the parsed YAML/JSON value of the variable
topic::linux::yq::env::strenv             # strenv(VAR_NAME): read env var as a string; does not parse; equivalent to env(VAR) | tostring
topic::linux::yq::env::envsubst           # envsubst: substitute ${VAR} and $VAR references in string values; like envsubst CLI
topic::linux::yq::env::arg                # --arg name value (not in yq v4 natively): pass shell variables via env(); or use --rawfile
topic::linux::yq::env::from-file          # -f / --from-file: read yq expression from a file; for complex multi-line expressions
topic::linux::yq::env::null-input-build   # -n with load(): build YAML from scratch using load or env; no stdin required
```

---

### Format Support

```
topic::linux::yq::format::yaml            # YAML (default): input and output format; preserves comments, anchors, style where possible
topic::linux::yq::format::json-in         # JSON input: auto-detected; yq reads JSON transparently; no flag needed
topic::linux::yq::format::json-out        # -o json / --output-format=json: output as compact or pretty JSON; use with -P for pretty
topic::linux::yq::format::json-pretty     # -o json -P: pretty-print JSON output with indentation
topic::linux::yq::format::xml-in          # XML input: -p xml / --input-format=xml; converts XML to YAML map internally
topic::linux::yq::format::xml-out         # -o xml: output as XML; round-trip possible; attribute prefix +@
topic::linux::yq::format::xml-attrs       # XML attributes: accessible as +@attr_name in yq expression; e.g., .root.element."+@id"
topic::linux::yq::format::csv-out         # -o csv: output array-of-arrays or array-of-objects as CSV rows; headers from keys
topic::linux::yq::format::tsv-out         # -o tsv: same as CSV but tab-separated
topic::linux::yq::format::toml-in         # TOML input (-p toml, experimental): convert TOML to YAML map; requires toml build tag
topic::linux::yq::format::toml-out        # -o toml (experimental): output as TOML; not all YAML structures map cleanly to TOML
topic::linux::yq::format::props-in        # -p props: Java .properties format as input; key=value lines → flat YAML map
topic::linux::yq::format::props-out       # -o props: output as Java .properties; flat maps only; nested → dotted keys
topic::linux::yq::format::shell-out       # -o shell: output as bash variable assignments; KEY=VALUE format; useful in scripts
topic::linux::yq::format::lua-out         # -o lua: output as Lua table literal (less common)
topic::linux::yq::format::conversion      # format conversion: yq -o json input.yaml converts YAML to JSON; round-trip via intermediate
```

---

### CLI Flags and Invocation

```
topic::linux::yq::cli::inplace            # -i / --inplace: modify the file in place; write result back to input file(s)
topic::linux::yq::cli::output-format      # -o / --output-format FORMAT: yaml (default), json, xml, csv, tsv, props, shell, toml, lua
topic::linux::yq::cli::input-format       # -p / --input-format FORMAT: force input format; useful when file extension is ambiguous
topic::linux::yq::cli::raw-output         # -r / --raw-output: print string values without YAML quoting; like jq -r
topic::linux::yq::cli::null-input         # -n / --null-input: no input; expression generates output from scratch
topic::linux::yq::cli::exit-status        # -e / --exit-status: exit 1 if result is null, false, or empty; useful in conditionals
topic::linux::yq::cli::prettyprint        # -P / --prettyPrint: pretty-print output with consistent indentation
topic::linux::yq::cli::indent             # --indent n: set indentation width (default 2); e.g., --indent 4
topic::linux::yq::cli::colors             # -C / --colors: force ANSI color output even when not a terminal; --no-colors to disable
topic::linux::yq::cli::from-file          # -f / --from-file: read expression from a file; for long or reusable expressions
topic::linux::yq::cli::split-exp          # --split-exp expr: write each document to a separate file named by expr result
topic::linux::yq::cli::front-matter       # --front-matter=extract|process: handle YAML front matter embedded in Markdown files
topic::linux::yq::cli::header-preprocess  # --header-preprocess: preserve XML declaration headers in XML round-trips
topic::linux::yq::cli::expression         # expression as first arg: yq 'expr' file; or yq -e 'expr' for exit status
topic::linux::yq::cli::stdin              # stdin: yq 'expr' without file args reads from stdin; cat file | yq 'expr'
topic::linux::yq::cli::verbose            # -v / --verbose: print detailed processing info; useful for debugging expression errors
```

---

### Pipeline Patterns

```
topic::linux::yq::patterns::kubectl-patch # kubectl get deployment | yq '.spec.replicas = 3' | kubectl apply -f - — inline patch
topic::linux::yq::patterns::inplace-set   # yq -i '.image.tag = env(TAG)' values.yaml — update Helm values from CI env var
topic::linux::yq::patterns::extract-field # yq '.metadata.name' manifest.yaml — extract a single field from a Kubernetes manifest
topic::linux::yq::patterns::merge-files   # yq '. *= load("overrides.yaml")' base.yaml — deep merge two YAML files
topic::linux::yq::patterns::yaml-to-json  # yq -o json config.yaml — convert YAML config to JSON for tools that require JSON
topic::linux::yq::patterns::json-to-yaml  # yq input.json — auto-detect JSON input; output YAML by default; clean conversion
topic::linux::yq::patterns::select-docs   # yq 'select(.kind == "Deployment")' k8s.yaml — filter specific resource kinds
topic::linux::yq::patterns::multi-file-merge # yq '.' f1.yaml f2.yaml — print all documents from multiple files in sequence
topic::linux::yq::patterns::count-items   # yq '.items | length' list.yaml — count items in a YAML list
topic::linux::yq::patterns::secret-b64    # yq '.data.password = ("mysecret" | @base64)' secret.yaml — encode k8s secret value
topic::linux::yq::patterns::env-substitution # yq '.host = strenv(HOSTNAME)' config.yaml — inject env var into config
topic::linux::yq::patterns::delete-key    # yq -i 'del(.debug)' config.yaml — remove a key from config in place
topic::linux::yq::patterns::xml-to-yaml   # yq -p xml -o yaml input.xml — convert XML to YAML for processing
topic::linux::yq::patterns::validate-field # yq -e '.version != null' config.yaml — exit 1 if required field missing; CI guard
topic::linux::yq::patterns::append-list   # yq -i '.tolerations += [{"key":"dedicated","value":"gpu"}]' deployment.yaml
topic::linux::yq::patterns::comment-strip # yq '... comments=""' config.yaml — remove all comments from YAML output
```

### Variants

```
topic::linux::yq::variants                # mikefarah yq (Go, this taxonomy) vs python kislyuk yq (jq wrapper) — different syntax; check which is installed
```

---

## Discovery and Help

```
topic::linux::fzf::model                  # fuzzy finder over ANY list: stdin lines in → interactively filtered selection out; composable everywhere
topic::linux::fzf::keybindings            # shell integration: Ctrl-R fuzzy history, Ctrl-T file picker into command line, Alt-C cd into dir
topic::linux::fzf::pipe-usage             # vi $(fzf); git branch | fzf | xargs git checkout; kill -9 $(ps aux | fzf | awk '{print $2}')
topic::linux::fzf::options                # --preview 'bat --color=always {}', -m multi-select, --query, --height 40%; FZF_DEFAULT_COMMAND='fd .'
topic::linux::zoxide::usage               # zoxide — frecency-ranked cd: z proj jumps to best match, zi interactive (fzf); learns from every cd
topic::linux::zoxide::setup               # eval "$(zoxide init bash)" in rc file; import from autojump/z; aliases cd if you want full takeover
topic::linux::tldr::usage                 # tldr tar — community example-first help; the 5 most common invocations instead of 400 flags; offline cache via client
topic::linux::man::sections               # sections: 1 user cmds, 2 syscalls, 3 libc, 4 devices, 5 file formats (fstab!), 7 misc (regex!), 8 admin; man 5 crontab vs man 1 crontab
topic::linux::man::search                 # man -k keyword (= apropos) search summaries; man -f name (= whatis) one-liner; man -K full-text
topic::linux::man::synopsis               # reading SYNOPSIS: [optional], <required>, ... repeatable, | alternatives; bold literal, italic replaceable
topic::linux::man::navigation             # man uses less: / search, n next, g/G, q; MANPAGER=bat for color; man N name selects section
topic::linux::man::help-option            # cmd --help — brief usage summary from the command itself; man / info for the full manual
topic::linux::info::usage                 # info coreutils — GNU hypertext manuals, often DEEPER than man for GNU tools; n/p/u node navigation, or pinfo
topic::linux::cheat::usage                # cheat tar — personal + community cheatsheets; cheat -e tar edits YOUR sheet — an Anki-adjacent memory prosthetic
topic::linux::navi::usage                 # navi — interactive cheat widget (Ctrl-G): browse .cheat snippets with fzf, fill placeholders, execute
```

---

## Editors

`vim` has its own full section below; emacs is covered at survival level.

```
topic::linux::emacs::what                 # emacs — the other editor OS: elisp-extensible, org-mode, tramp; heavier install than vi on servers
topic::linux::emacs::keys                 # notation: C-x C-s save, C-x C-c quit, C-g cancel, M-x command; C-h t built-in tutorial
topic::linux::emacs::daemon               # emacs --daemon + emacsclient -t — instant terminal frames off one persistent session
topic::linux::emacs::tramp                # /ssh:user@host:/etc/nginx.conf — edit remote (and /sudo::) files through a local emacs
```

---

## vim

Vim and Neovim in full: modal grammar, motions, text objects,
operators, registers, macros, marks, Ex commands, search and
substitution, windows/buffers, configuration, and Neovim extensions.

### Mental Model and Modes

```
topic::linux::vim::model::modal-editing   # the core insight: Normal is the default, Insert is the exception
topic::linux::vim::model::operator-motion # Vim grammar: [count] operator [count] motion — compose rather than memorize
topic::linux::vim::model::dot-repeat      # . repeats the last change — design edits to be repeatable
topic::linux::vim::model::text-object-thinking # think in text objects (word, sentence, block) not character positions
topic::linux::vim::modes::normal          # Normal mode: navigation, operators, commands — home position
topic::linux::vim::modes::insert          # Insert mode: text entry, Ctrl+r register, Ctrl+o single Normal command
topic::linux::vim::modes::visual          # Visual mode: v (char), V (line), Ctrl+v (block) — selection before operator
topic::linux::vim::modes::visual-block    # Visual block: columnar editing, I and A for multi-line insert
topic::linux::vim::modes::command-line    # Command-line mode (Ex): :command, /search, ?search, !shell
topic::linux::vim::modes::replace         # Replace mode: R overwrites, r replaces single char
topic::linux::vim::modes::operator-pending # Operator-pending: waiting for motion after d/y/c — shows Vim grammar
```

---

### Motions

```
topic::linux::vim::motion::basic          # h j k l — character/line movement; prefer over arrow keys
topic::linux::vim::motion::word           # w W b B e E — word and WORD boundaries (punctuation vs whitespace)
topic::linux::vim::motion::line           # 0 ^ $ g_ — start of line, first non-blank, end of line
topic::linux::vim::motion::screen         # H M L — screen top/middle/bottom; gg G — file start/end
topic::linux::vim::motion::paragraph      # { } — paragraph jumps; ( ) — sentence jumps
topic::linux::vim::motion::find-char      # f F t T — find character on line; ; , to repeat/reverse
topic::linux::vim::motion::search-motion  # / ? n N — search as a motion — usable with operators
topic::linux::vim::motion::percent        # % — matching bracket/paren/brace/tag jump
topic::linux::vim::motion::line-number    # :N or NG — jump to line number
topic::linux::vim::motion::goto-line      # gg / G / :N / NG — jump to first, last, or a given line
topic::linux::vim::motion::scroll         # Ctrl+d/u half-page; Ctrl+f/b full-page; zz zt zb reposition
topic::linux::vim::motion::count          # [count]motion: 3w, 5j — multiply any motion
```

---

### Text Objects

```
topic::linux::vim::textobj::word          # iw aw — inner word, a word (with surrounding space)
topic::linux::vim::textobj::WORD          # iW aW — inner WORD (whitespace-delimited)
topic::linux::vim::textobj::sentence      # is as — inner sentence, a sentence
topic::linux::vim::textobj::paragraph     # ip ap — inner paragraph, a paragraph
topic::linux::vim::textobj::delimited     # i( a( i[ a[ i{ a{ i< a< — inside or around delimiters
topic::linux::vim::textobj::quotes        # i" a" i' a' i` a` — inside or around quote pairs
topic::linux::vim::textobj::tag           # it at — inside or around XML/HTML tag
topic::linux::vim::textobj::indent        # ii ai — indent-based text objects (vim-indent-object plugin)
topic::linux::vim::textobj::custom        # nvim-treesitter-textobjects: @function.inner, @class.outer, @parameter.inner
```

---

### Operators

```
topic::linux::vim::operator::delete       # d — delete (cut); dd — delete line; D — delete to end of line
topic::linux::vim::operator::change       # c — change (delete + insert); cc — change line; C — change to EOL
topic::linux::vim::operator::yank         # y — yank (copy); yy — yank line
topic::linux::vim::operator::put          # p P — put after/before cursor; ]p paste with indent adjustment
topic::linux::vim::operator::indent       # > < — indent / dedent; == auto-indent; gg=G indent whole file
topic::linux::vim::operator::case         # ~ toggle case; gu gU lowercase / uppercase; gUiw common pattern
topic::linux::vim::operator::comment      # gc (vim-commentary / Comment.nvim) — toggle comment; gcc for line
topic::linux::vim::operator::format       # gq — format to textwidth; gw format without moving cursor
topic::linux::vim::operator::surround     # ys cs ds (vim-surround / nvim-surround) — add, change, delete surroundings
topic::linux::vim::operator::filter       # ! — filter through external command; :%!jq . to format JSON
topic::linux::vim::edit::undo             # u undo; U undo all edits on the last-changed line; [count]u; g- / :earlier N and g+ / :later N walk the undo timeline
topic::linux::vim::edit::redo             # Ctrl-R redo — reverses u; pairs with vim::edit::undo
topic::linux::vim::edit::delete-motion    # d{motion} — delete over any motion: dw, d$, dG, dt), d/pattern
```

---

### Insert Mode

```
topic::linux::vim::insert::enter          # i I a A o O — six entry points, each places cursor differently
topic::linux::vim::insert::ctrl-r         # Ctrl+r {register} — paste register content without leaving Insert
topic::linux::vim::insert::ctrl-o         # Ctrl+o — execute one Normal command then return to Insert
topic::linux::vim::insert::completion     # Ctrl+n / Ctrl+p — keyword completion; Ctrl+x submode for specialized
topic::linux::vim::insert::ctrl-w-u       # Ctrl+w delete word back; Ctrl+u delete to line start
topic::linux::vim::insert::ctrl-t-d       # Ctrl+t indent; Ctrl+d dedent (in Insert mode)
topic::linux::vim::insert::abbreviations  # :iabbrev — Insert-mode abbreviation expansion
```

---

### Visual Mode

```
topic::linux::vim::visual::select         # v (char), V (line), Ctrl+v (block) — entering Visual modes
topic::linux::vim::visual::block-insert   # Ctrl+v select → I or A → type → Esc — columnar multi-line insert
topic::linux::vim::visual::block-change   # Ctrl+v select → c → type → Esc — replace column
topic::linux::vim::visual::reselect       # gv — reselect last visual selection
topic::linux::vim::visual::ex-on-range    # : from Visual creates :'<,'> range — applies Ex command to selection
```

---

### Ex Commands and Command Line Mode

```
topic::linux::vim::ex::write-quit         # :w :q :wq :x :wqa — save and quit variants
topic::linux::vim::ex::ranges             # line ranges: :1,5 :.+1,$ :'<,'> :% — scoping commands
topic::linux::vim::ex::global             # :g/pattern/command — execute command on all matching lines
topic::linux::vim::ex::global-invert      # :v/pattern/command (:g!) — execute on non-matching lines
topic::linux::vim::ex::substitute         # :s/pattern/replace/flags — substitution; :% global; flags g c i
topic::linux::vim::ex::read-write         # :r file read into buffer; :w file write selection to file
topic::linux::vim::ex::shell              # :! command run shell; :r !command insert output into buffer
topic::linux::vim::ex::sort               # :sort — sort lines; :sort! reverse; :sort u unique; :sort n numeric
topic::linux::vim::ex::norm               # :norm — run Normal mode commands on a range of lines
topic::linux::vim::ex::help               # :h[elp] topic — built-in help; Ctrl+] to follow tags
```

---

### Search and Substitution

```
topic::linux::vim::search::basic          # /pattern <CR> forward; ? backward; n N next/previous
topic::linux::vim::search::nohlsearch     # :noh — clear highlights; :set hlsearch incsearch
topic::linux::vim::search::very-magic     # \v flag: most chars regex-special — closer to PCRE
topic::linux::vim::search::word-boundary  # \<word\> default magic; \b in \v mode
topic::linux::vim::search::substitute     # :%s/old/new/gc — global substitution with confirm
topic::linux::vim::search::substitute-groups # capturing groups \1 \2 in replacement; \v mode (...) syntax
topic::linux::vim::search::star           # * # — search word under cursor forward / backward
topic::linux::vim::search::gn             # gn motion — select next match; combine with operator
topic::linux::vim::search::multifile      # :vimgrep /pattern/ ** — search across files into quickfix
```

---

### Registers

```
topic::linux::vim::registers::named       # a-z named registers: "ayy yank into a; "ap paste from a
topic::linux::vim::registers::unnamed     # "" unnamed register — destination for d, c, y by default
topic::linux::vim::registers::yank        # "0 yank register — last explicit yank only (not d/c)
topic::linux::vim::registers::black-hole  # "_ black hole — discard without affecting other registers
topic::linux::vim::registers::clipboard   # "+ system clipboard; "* X11 primary selection (Linux)
topic::linux::vim::registers::expression  # "= expression register — prompts for expression; useful in macros
topic::linux::vim::registers::search      # "/ search register — holds last search pattern; writable
topic::linux::vim::registers::readonly    # ". last inserted text; "% filename; "# alternate; ": last command
topic::linux::vim::registers::small-delete # "- small delete register — last delete smaller than a line
```

---

### Macros

```
topic::linux::vim::macro::record          # q{register} start recording; q stop; @{register} play back
topic::linux::vim::macro::repeat          # @@ replay last macro; [count]@a repeat N times
topic::linux::vim::macro::edit            # paste register → edit text → yank back into register
topic::linux::vim::macro::recursive       # call macro from within itself at end — infinite repetition
topic::linux::vim::macro::on-lines        # select lines Visual → :norm @a — run macro on each line
topic::linux::vim::macro::design          # design to be repeatable: terminate on failure, use $ not char count
```

---

### Marks and Jumps

```
topic::linux::vim::marks::local           # ma–mz lowercase — local to buffer; `a exact; 'a line
topic::linux::vim::marks::global          # mA–mZ uppercase — global (cross-file); persisted in shada
topic::linux::vim::marks::special         # `. last change; `^ last insert exit; `[ `] last yank/change extent
topic::linux::vim::marks::jumplist        # Ctrl+o / Ctrl+i — jump back and forward through jump history
topic::linux::vim::marks::changelist      # g; g, — navigate change history within buffer
topic::linux::vim::marks::gd              # gd / gD — go to local / global declaration
```

---

### Windows, Tabs and Buffers

```
topic::linux::vim::buffers::basics        # :ls :bn :bp :b# :bN — list and navigate buffers
topic::linux::vim::buffers::delete        # :bd close buffer; :bd! force; keep vs discard distinction
topic::linux::vim::buffers::arglist       # :args :argdo — operate on argument list
topic::linux::vim::windows::split         # :sp :vsp Ctrl+w s Ctrl+w v — horizontal and vertical splits
topic::linux::vim::windows::navigate      # Ctrl+w h/j/k/l move between windows; Ctrl+w w cycle
topic::linux::vim::windows::resize        # Ctrl+w = equalize; Ctrl+w _ max height; Ctrl+w | max width
topic::linux::vim::windows::move          # Ctrl+w H/J/K/L move window to edge; Ctrl+w T to new tab
topic::linux::vim::tabs::basics           # :tabnew :tabn :tabp gt gT — create and navigate tabs
topic::linux::vim::quickfix::basics       # :copen :cn :cp :cclose — quickfix list
topic::linux::vim::loclist::basics        # :lopen :ln :lp — location list (window-local quickfix)
```

---

### Configuration and Vimscript

```
topic::linux::vim::config::vimrc          # ~/.vimrc / ~/.config/nvim/init.vim — startup configuration
topic::linux::vim::config::options        # :set :setlocal :setglobal — scoped option setting
topic::linux::vim::config::mappings       # :nmap :imap :vmap — mode-specific mappings; <leader> key
topic::linux::vim::config::mappings-noremap # :noremap — prevent recursive mapping; always prefer noremap
topic::linux::vim::config::autocmd        # :autocmd event pattern command — file type hooks, BufWritePre
topic::linux::vim::config::augroup        # :augroup Name ... END — prevent duplicate autocmd registration
topic::linux::vim::config::functions      # function! Name(args) ... endfunction — Vimscript basics
topic::linux::vim::config::statusline     # &statusline / &winbar — format strings %f %l %c %p%%
topic::linux::vim::config::filetype       # filetype plugin indent on — enables filetype detection chain
topic::linux::vim::config::colorscheme    # :colorscheme, highlight groups, termguicolors
```

---

### Neovim Extensions

```
topic::linux::vim::nvim::lua-config       # init.lua: require(), vim.opt, vim.keymap.set(), vim.api
topic::linux::vim::nvim::lsp              # built-in LSP client: lspconfig, go-to-definition, hover, references
topic::linux::vim::nvim::lsp-keymaps      # gd gr K gi — LSP navigation keymaps; vim.lsp.buf.*
topic::linux::vim::nvim::treesitter       # nvim-treesitter: syntax highlighting, text objects, incremental selection
topic::linux::vim::nvim::telescope        # telescope.nvim: fuzzy finder; <leader>ff files, <leader>fg grep
topic::linux::vim::nvim::completion       # nvim-cmp: completion engine, sources (LSP, buffer, path, snippets)
topic::linux::vim::nvim::snippets         # LuaSnip: snippet expansion, jump between placeholder nodes
topic::linux::vim::nvim::diagnostics      # vim.diagnostic: signs, virtual text, float, :DiagnosticSetLocList
topic::linux::vim::nvim::lazy             # lazy.nvim: spec format, lazy loading, lockfile
topic::linux::vim::nvim::which-key        # which-key.nvim: keybinding discovery, group labels
topic::linux::vim::nvim::terminal         # :terminal, Terminal mode, Ctrl+\ Ctrl+n to return to Normal
```

### Sysadmin Survival

```
topic::linux::vim::sysadmin-role          # vi(m) is ALWAYS there: visudo, crontab -e, vipw, rescue shells, EDITOR default — a sysadmin cannot avoid it
topic::linux::vim::server-vimrc           # minimal portable .vimrc: syntax on, set number paste ruler; vim -u NONE to bypass broken config
topic::linux::vim::recovery               # .swp swap files after crash: vim -r file recovers; delete stale swaps to silence warnings
topic::linux::vim::cli                    # launch flags: vim +N file (jump to line), +/pat (jump to match), -R readonly, -d/vimdiff (diff two files), -o/-O split-open, -u NONE clean config
```

---

## Environment and Small Utilities

```
topic::linux::env::print-run              # env — list exported vars; env VAR=x cmd — run with modified env without polluting the shell
topic::linux::env::clean-unset            # env -i cmd — EMPTY environment (test daemon-like conditions); env -u VAR cmd — drop one var
topic::linux::env::shebang                # #!/usr/bin/env bash — PATH-based interpreter lookup; the portable shebang idiom
topic::linux::export::semantics           # VAR=x sets shell var; export VAR pushes it to child processes — children never see unexported vars
topic::linux::export::forms               # export VAR=x combined; export -p list; export -n unexport; VAR=x cmd — one command only, no shell change
topic::linux::printenv::usage             # printenv — exported env only; printenv VAR prints value, exit 1 if unset (scriptable check)
topic::linux::read::flags                 # read -r var — ALWAYS -r (raw, no backslash mangling); -p prompt, -s silent (passwords), -t timeout, -n N chars
topic::linux::read::loop                  # while IFS= read -r line; do ...; done < file — the canonical safe line loop; -d '' with find -print0
topic::linux::read::split                 # IFS=: read -r user _ uid _ <<< "$line" — split a line into fields in pure shell; -a into array
topic::linux::mktemp::usage               # tmp=$(mktemp) / dir=$(mktemp -d) — race-free temp paths; never hand-roll /tmp/$$
topic::linux::mktemp::cleanup             # pair with trap 'rm -rf "$tmp"' EXIT — guaranteed cleanup on success, failure, or Ctrl-C
topic::linux::date::format                # date +%F (2026-07-07), +%T, +%Y%m%d-%H%M%S for filenames, -Is ISO-8601; %s epoch seconds
topic::linux::date::parse                 # GNU date -d 'yesterday' / -d '@1720000000' / -d '2026-01-01 +30 days' — date math; -u UTC
topic::linux::date::gnu-vs-bsd            # -d parsing is GNU; BSD/macOS uses -v+1d and -r epoch — script portability trap
topic::linux::cal::usage                  # cal — month calendar; cal -3 previous/current/next month; cal 2026 whole year; ncal (Debian) vertical layout
topic::linux::sleep::usage                # sleep 5 / 0.5 / 2m / 1h — pause; in retry loops: until cmd; do sleep 2; done; not a scheduler — cron/timers are
topic::linux::timeout::usage              # timeout 30s cmd — kill cmd after limit; exit 124 = timed out; -k 10s follow-up SIGKILL; -s signal choice
topic::linux::timeout::recipe             # wrap flaky network commands in automation: timeout 10 curl ... || fallback; guards hung mounts/DNS
topic::linux::envsubst::usage             # envsubst < tmpl > out — replace ${VARS} with environment values; config templating in CI/containers
topic::linux::envsubst::restrict          # envsubst '$HOST $PORT' — substitute ONLY listed vars (protect nginx's own $variables in templates)
topic::linux::expect::model               # expect — script interactive prompts: spawn cmd, expect "Password:", send "x\r"; TCL-based
topic::linux::expect::autoexpect          # autoexpect records a session into a script; embed expect <<EOF in bash for one-offs
topic::linux::expect::alternatives        # prefer non-interactive designs first: SSH keys, --password-file flags, sshpass, Ansible — expect is brittle last resort
topic::linux::getconf::usage              # getconf ARG_MAX / PAGE_SIZE / _NPROCESSORS_ONLN / PATH_MAX / — query kernel+libc limits POSIX-portably
topic::linux::base64::encode              # base64 file / printf '%s' str | base64 — encode bytes to ASCII; reads stdin or a file; wraps at 76 cols by default
topic::linux::base64::decode              # base64 -d / --decode — decode ASCII back to raw bytes; tolerant of embedded newlines and whitespace
topic::linux::base64::wrap                # -w0 (GNU) emit one unbroken line — REQUIRED for HTTP headers/env vars; BSD/macOS uses -b N; portable: | tr -d '\n'
topic::linux::base64::basic-auth          # printf '%s' "$user:$pass" | base64 → Authorization: Basic <b64>; printf '%s' avoids the trailing newline that corrupts the token
```

---

## Binary Inspection

```
topic::linux::xxd::dump                   # xxd file | less — hex + ASCII dump; -l len limit, -s offset seek, -c cols width
topic::linux::xxd::reverse                # xxd -r — hex dump BACK to binary (unique among the three); edit binaries: xxd → edit → xxd -r
topic::linux::xxd::plain                  # xxd -p plain hex stream (and -r -p back) — hex-encode data for transport/diffing; vim :%!xxd trick
topic::linux::od::usage                   # od -c file — every byte as char/escape (see \r\n, \0, tabs — line-ending forensics); -A x addresses
topic::linux::od::formats                 # od -t x1 (hex bytes), -t d4 (int32s), -j skip, -N length — POSIX-portable dumper, always present
topic::linux::hexdump::canonical          # hexdump -C — the classic 16-bytes-per-line hex+ASCII view (hd shortcut); -n length, -s skip
topic::linux::hexdump::format             # hexdump -e custom format strings — extract fixed-width binary records; no reverse mode (that's xxd -r)
```

---

## Script Development Tooling

```
topic::linux::shellcheck::usage           # shellcheck script.sh — static analysis; the single highest-leverage bash quality tool; run in CI
topic::linux::shellcheck::codes           # SC2086 unquoted expansion, SC2046 word-split $(), SC2034 unused var — the big three; wiki explains each
topic::linux::shellcheck::directives      # # shellcheck disable=SC2086 (justify it!), source=path for followed files; -x follow sourced files
topic::linux::shellcheck::severity        # -S error/warning/info/style gate level; -f gcc/json output formats for editors and pipelines
topic::linux::shfmt::usage                # shfmt -i 2 -bn -ci -sr — canonical formatter; -d diff mode for CI, -w write; pairs with shellcheck
topic::linux::shfmt::dialects             # -ln bash/posix/mksh — parse dialect; also formats mvdan-sh embedded (Taskfile) shell
topic::linux::bashdb::usage               # bashdb script.sh — step/next/break/print debugger for bash; heavier than set -x, for gnarly logic
topic::linux::kcov::usage                 # kcov outdir ./script.sh — line coverage for shell scripts (works with bats tests); HTML + cobertura reports
topic::linux::hyperfine::usage            # hyperfine 'cmd1' 'cmd2' — statistical CLI benchmarking: warmup runs, mean±σ, relative comparison
topic::linux::hyperfine::options          # --warmup 3, --prepare 'sync; drop caches', --export-markdown/-json, -P param scan 1 8 — honest measurements
```

---

## Shell Environment

Interactive-shell glue: startup files, environment, terminal. The scripting
*language* is the next section.

```
topic::linux::shell::login-vs-interactive # login shell reads /etc/profile + ~/.profile|~/.bash_profile; non-login interactive reads ~/.bashrc
topic::linux::shell::startup-order        # bash login: /etc/profile → ~/.bash_profile (or ~/.bash_login or ~/.profile, first found)
topic::linux::shell::profile-files        # /etc/profile (system-wide login), /etc/profile.d/*.sh (drop-in), ~/.bash_profile (user login)
topic::linux::shell::bashrc               # /etc/bashrc (Red Hat) or /etc/bash.bashrc (Debian); ~/.bashrc (per-user interactive)
topic::linux::shell::logout               # ~/.bash_logout — runs on logout of login shell; common use: clear history, lock screen
topic::linux::shell::env-precedence       # shell var vs exported var; child processes get exported vars only; `env` shows exported
topic::linux::shell::path                 # PATH=/usr/local/bin:/usr/bin:/bin; never put . in PATH (security); export PATH=$PATH:new
topic::linux::shell::ld-library-path      # LD_LIBRARY_PATH — runtime linker search; usually wrong fix — prefer /etc/ld.so.conf.d/ + ldconfig
topic::linux::shell::ldconfig             # ldconfig — rebuild /etc/ld.so.cache from /etc/ld.so.conf + drop-ins; ldconfig -p lists
topic::linux::shell::ldd                  # ldd binary — list shared library dependencies and resolved paths; "not found" = missing lib
topic::linux::shell::alias                # alias ll='ls -la'; unalias; persist in ~/.bashrc; aliases NOT inherited by scripts
topic::linux::shell::history              # ~/.bash_history; HISTSIZE in-mem, HISTFILESIZE on-disk; HISTCONTROL=ignoredups:ignorespace
topic::linux::shell::history-search       # Ctrl-R reverse-i-search; !! last cmd; !$ last arg; !N command N; history | grep pat
topic::linux::shell::default-shell        # chsh -s /bin/zsh user — change login shell; /etc/shells lists permitted shells
topic::linux::shell::tty-pts              # /dev/tty (physical), /dev/pts/N (pseudo-terminal allocated for ssh/screen/tmux); who/w shows
topic::linux::shell::stty                 # stty -a — terminal settings; stty sane to recover broken terminal; stty rows/cols
topic::linux::shell::reset                # reset / tput reset — restore terminal after binary output garbled it
topic::linux::shell::locale               # locale; LANG, LC_ALL, LC_CTYPE; update-locale (Debian) / localectl (systemd); UTF-8 default
topic::linux::shell::timezone             # timedatectl set-timezone Europe/Sofia; /etc/localtime symlink; tzdata package
topic::linux::shell::motd                 # /etc/motd (static), /etc/issue (pre-login), /etc/update-motd.d/ (Ubuntu dynamic) — banners
topic::linux::shell::prompt               # PS1 prompt: \u user, \h host, \w cwd, \d date, \t time; \$ prints # for root, $ otherwise
```

---

## Shell Scripting

The full bash-as-a-language taxonomy under `topic::linux::script::*` —
invocation, quoting, expansions, arrays, control flow, tests, functions,
redirection, traps, error handling, debugging, `set`/`shopt`, argument
parsing, builtins, portability, and safe-script patterns. Interactive-shell
glue is the previous section; script-quality tooling (`shellcheck`, `shfmt`,
`bashdb`, `kcov`) is in [Script Development Tooling](#script-development-tooling).

### Mental Model

```
topic::linux::script::model::shell-vs-lang # bash is both an interactive shell and a scripting language — scripts prefer strict, quoted, tested style
topic::linux::script::model::shebang      # #!/usr/bin/env bash — portable shebang; #!/bin/bash may point to old bash (macOS = 3.2)
topic::linux::script::model::comments     # # starts a comment to end of line (not inside quotes or words); no block comments — : '...' is the usual workaround
topic::linux::script::model::exit-codes   # 0 = success; 1–255 = failure; last command's exit code is $?; scripts should propagate meaningfully
topic::linux::script::model::word-splitting # unquoted expansions split on IFS characters into separate words — root cause of countless bugs
topic::linux::script::model::expansion-order # brace → tilde → parameter/variable/arithmetic/command → word splitting → pathname — ORDER MATTERS
topic::linux::script::model::command-types # builtin > function > alias > external — `type -a cmd` shows resolution order
topic::linux::script::model::subshell-vs-child # ( ) / pipelines / $() run in subshells — variable changes don't propagate to parent
topic::linux::script::model::posix-vs-bash # bash extends POSIX sh; portable scripts avoid [[ ]], arrays, process substitution, ${var,,} etc.
topic::linux::script::model::interactive-vs-script # interactive shells read ~/.bashrc; login shells read ~/.bash_profile; scripts read neither by default
```

---

### Script Invocation and Execution

```
topic::linux::script::invoke::shebang-line # first line #!/usr/bin/env bash chooses interpreter; works regardless of execute permission when via `bash script`
topic::linux::script::invoke::chmod-x     # chmod +x script.sh — make directly executable; then ./script.sh uses shebang
topic::linux::script::invoke::explicit-bash # bash script.sh — bypasses shebang; useful for debugging or running without +x
topic::linux::script::invoke::source      # `source file` or `. file` — runs in current shell; variables/functions defined persist
topic::linux::script::invoke::source-vs-exec # source runs in current shell; executing forks a subshell — critical difference for env setup scripts
topic::linux::script::invoke::bash-c      # bash -c 'commands' — run one-liner in a fresh shell
topic::linux::script::invoke::bash-flags  # bash -x (trace), -e (errexit), -u (nounset), -n (noexec/syntax check), -v (verbose)
topic::linux::script::invoke::login-interactive # -l login, -i interactive — affects which startup files are read
topic::linux::script::invoke::path-lookup # PATH determines where external commands are found; `command -v foo` / `which foo` / `type foo` resolve
```

---

### Quoting

```
topic::linux::script::quote::single       # 'literal' — no expansion at all, even $ and \ are literal; only ' cannot appear
topic::linux::script::quote::double       # "string" — $var, $(cmd), `cmd`, \ expanded; * and globs NOT expanded inside
topic::linux::script::quote::backslash    # \ escapes next character; \$ \" \\ \` — outside quotes escapes whitespace too
topic::linux::script::quote::ansi-c       # $'...' — ANSI-C quoting; \n \t \x41 \u00e9 interpreted; best for control chars in scripts
topic::linux::script::quote::locale       # $"..." — locale-translated string (gettext); rarely used in practice
topic::linux::script::quote::concatenation # adjacent quotes concatenate: "$var"'literal'"$other" — no + operator needed
topic::linux::script::quote::single-inside-single # 'it'\''s' — close, escaped-apostrophe, reopen; ugly but standard pattern
topic::linux::script::quote::when-to-quote # always quote variable expansions "$var" unless you deliberately want word splitting or globbing
topic::linux::script::quote::heredoc-quoting # <<'EOF' disables expansion inside heredoc; <<EOF expands — single-quote the delimiter to inhibit
```

---

### Variables and Scope

```
topic::linux::script::var::assignment     # NAME=value — NO spaces around = ; `NAME = value` is command invocation, not assignment
topic::linux::script::var::expansion      # $NAME or ${NAME} — brace form needed when followed by name chars: ${NAME}_suffix
topic::linux::script::var::local          # `local x=1` inside functions — dynamic scope; without local, function modifies caller's variable
topic::linux::script::var::readonly       # `readonly NAME=value` or `declare -r` — prevents reassignment; useful for constants
topic::linux::script::var::export         # `export NAME` / `export NAME=value` — child processes inherit the variable
topic::linux::script::var::declare        # declare -i integer, -a indexed array, -A assoc array, -r readonly, -x export, -l lowercase, -u uppercase
topic::linux::script::var::unset          # `unset NAME` — remove variable; `unset -f NAME` — remove function
topic::linux::script::var::positional     # $1 $2 ... $9 ${10} — positional parameters; shift drops $1 and renumbers
topic::linux::script::var::special        # $0 script name, $# argc, $@ args, $* args joined, $? last exit, $$ PID, $! bg PID, $_ last arg
topic::linux::script::var::at-vs-star     # "$@" → separate quoted args; "$*" → single string joined by IFS[0] — always "$@" for forwarding args
topic::linux::script::var::bashpid-vs-dollardollar # $$ is parent PID even in subshells; $BASHPID is the actual subshell PID
topic::linux::script::var::default-empty  # uninitialized variables expand to empty string unless `set -u` / `nounset` is on
topic::linux::script::var::dynamic-scope  # bash uses dynamic scoping — `local` in caller is visible to callee; surprising vs lexical-scoped languages
```

---

### Parameter Expansion

```
topic::linux::script::param::default      # ${var:-default} — use default if var unset or empty; :- with colon checks empty too
topic::linux::script::param::assign-default # ${var:=default} — assign default to var if unset/empty and return it
topic::linux::script::param::error-if-unset # ${var:?message} — exit with error and message if unset/empty; good for required-args
topic::linux::script::param::alternate    # ${var:+alt} — return alt only if var is set and non-empty; else empty string
topic::linux::script::param::length       # ${#var} — length of string; ${#arr[@]} — number of array elements
topic::linux::script::param::substring    # ${var:offset:length} — substring by position; negative offset counts from end (needs space: ${var: -3})
topic::linux::script::param::prefix-remove # ${var#pattern} shortest prefix match; ${var##pattern} longest — pattern is GLOB not regex
topic::linux::script::param::suffix-remove # ${var%pattern} shortest suffix match; ${var%%pattern} longest
topic::linux::script::param::replace      # ${var/pat/repl} first match; ${var//pat/repl} all matches; ${var/#pat/repl} at start; ${var/%pat/repl} at end
topic::linux::script::param::case-lower   # ${var,} first char lower; ${var,,} all chars lower (bash 4+)
topic::linux::script::param::case-upper   # ${var^} first char upper; ${var^^} all chars upper (bash 4+)
topic::linux::script::param::case-toggle  # ${var~} first char toggle; ${var~~} all chars toggle case
topic::linux::script::param::indirection  # ${!var} — indirect reference: if var=foo, expands $foo; also ${!prefix*} lists matching names
topic::linux::script::param::array-keys   # ${!arr[@]} — list keys/indices of array (works for both indexed and associative)
topic::linux::script::param::parameter-q  # ${var@Q} — quoted reusable form; @E escapes, @P expands PS1-style, @A declare-statement form (bash 4.4+)
topic::linux::script::param::dirname-basename # ${path##*/} → basename; ${path%/*} → dirname — pure-bash, no fork for basename/dirname commands
topic::linux::script::param::strip-ext    # ${file%.*} strips last extension; ${file%%.*} strips everything from first dot
```

---

### Brace, Tilde, and Pathname Expansion

```
topic::linux::script::expand::brace-list  # {a,b,c} — comma list: foo{1,2,3} → foo1 foo2 foo3; happens BEFORE variable expansion
topic::linux::script::expand::brace-range # {1..10} integer range; {a..z} letter range; {01..10} zero-padded; {10..1..2} step
topic::linux::script::expand::brace-combination # {a,b}{1,2} → a1 a2 b1 b2 — cartesian product via adjacent braces
topic::linux::script::expand::brace-literal # brace expansion is LITERAL text generation — happens before globbing, can produce non-existent paths
topic::linux::script::expand::tilde-home  # ~ → $HOME; ~user → user's home; ~+ → $PWD; ~- → $OLDPWD
topic::linux::script::expand::glob-star   # * matches any chars except leading . ; matches filenames in current directory
topic::linux::script::expand::glob-question # ? matches exactly one character
topic::linux::script::expand::glob-class  # [abc] / [a-z] / [!abc] character classes; [:alpha:] [:digit:] POSIX classes inside [[: :]]
topic::linux::script::expand::globstar    # ** recursive glob — requires `shopt -s globstar`; ** matches files+dirs recursively
topic::linux::script::expand::extglob     # `shopt -s extglob` — ?(pat) *(pat) +(pat) @(pat) !(pat) extended pattern operators
topic::linux::script::expand::nullglob    # `shopt -s nullglob` — non-matching glob expands to nothing instead of literal pattern
topic::linux::script::expand::failglob    # `shopt -s failglob` — non-matching glob is an error; good for scripts that expect files
topic::linux::script::expand::dotglob     # `shopt -s dotglob` — * matches dotfiles too; default is to exclude hidden
topic::linux::script::expand::nocaseglob  # `shopt -s nocaseglob` — case-insensitive glob matching
topic::linux::script::expand::no-glob-quoted # quoting disables globbing: "*.txt" is literal; `set -f` / `set -o noglob` disables globally
```

---

### Command and Process Substitution

```
topic::linux::script::subst::dollar-paren # $(command) — command substitution; captures stdout; trailing newlines trimmed
topic::linux::script::subst::backticks    # `command` — older form; does not nest cleanly, different backslash rules; prefer $()
topic::linux::script::subst::nesting      # $(outer $(inner)) — $() nests naturally; backticks need escaping: `outer \`inner\``
topic::linux::script::subst::trailing-newlines # command substitution trims ALL trailing newlines — can break if you need them (hack: $(cmd; echo x) ; ${var%x})
topic::linux::script::subst::word-split-risk # unquoted $() is subject to word splitting + globbing — always quote: "$(cmd)"
topic::linux::script::subst::process-sub-input # <(command) — process substitution; gives a /dev/fd/N path for reading command's output
topic::linux::script::subst::process-sub-output # >(command) — writes to the named fd; command reads from it; useful with tee >(...) >(...)
topic::linux::script::subst::diff-two-commands # diff <(cmd1) <(cmd2) — classic process substitution use: compare outputs without temp files
topic::linux::script::subst::read-while-loop # while IFS= read -r line; do ...; done < <(cmd) — avoids subshell loss from `cmd | while`
```

---

### Arithmetic

```
topic::linux::script::arith::dollar-paren-paren # $((expr)) — arithmetic expansion; returns value; supports + - * / % ** (power), << >> & | ^ ~
topic::linux::script::arith::paren-paren  # ((expr)) — arithmetic command; exit status 0 if non-zero result, 1 if zero — USEFUL IN IF
topic::linux::script::arith::let          # `let "x = 1 + 2"` — older arithmetic command; $(( )) is preferred
topic::linux::script::arith::no-dollar-inside # inside $(( )) variables don't need $ : $((x + 1)) works; but $x also works
topic::linux::script::arith::increment    # ((x++)) post-increment, ((++x)) pre-increment; same for --
topic::linux::script::arith::compound-assign # ((x += 5)) += -= *= /= %= &= |= ^= <<= >>= — compound assignment
topic::linux::script::arith::comparison   # (( a < b )) ; (( a == b )) — C-style comparisons inside (( )); use with if
topic::linux::script::arith::ternary      # $(( cond ? a : b )) — C-style ternary inside arithmetic context
topic::linux::script::arith::integer-only # bash arithmetic is INTEGER ONLY — no floats; use awk, bc, or dc for floating point
topic::linux::script::arith::base-prefix  # 0x hex, 0 octal, N# arbitrary base: 2#1010 = 10, 16#ff = 255
topic::linux::script::arith::bc-for-floats # echo "scale=4; 22/7" | bc -l — bc handles arbitrary precision including floats
```

---

### Arrays

```
topic::linux::script::array::indexed-declare # declare -a arr ; or arr=(a b c) ; bash 4+ required for full features
topic::linux::script::array::indexed-assign # arr[0]=x ; arr+=(y z) — append with += ; arr=() empties the array
topic::linux::script::array::assoc-declare # declare -A map — REQUIRED for associative arrays; without -A they're indexed and keys coerce to 0
topic::linux::script::array::assoc-assign # map[key]=value ; map=([k1]=v1 [k2]=v2) — key-value syntax
topic::linux::script::array::expand-all   # "${arr[@]}" — each element as separate quoted word; standard for iteration
topic::linux::script::array::expand-star  # "${arr[*]}" — all elements as single string joined by IFS[0] — rarely what you want
topic::linux::script::array::element      # ${arr[i]} — single element; no quotes makes it subject to word splitting if it contains spaces
topic::linux::script::array::length       # ${#arr[@]} — number of elements (NOT highest index — sparse arrays confuse this)
topic::linux::script::array::keys-indices # "${!arr[@]}" — list of keys/indices; iterate: for k in "${!map[@]}"; do ...
topic::linux::script::array::slice        # "${arr[@]:offset:length}" — subset of array elements; negative offset for end-relative
topic::linux::script::array::element-length # ${#arr[i]} — length of element at index i; not the same as ${#arr[@]}
topic::linux::script::array::unset-element # unset 'arr[2]' — removes element; indices are NOT renumbered, creating a gap
topic::linux::script::array::copy         # new_arr=("${old_arr[@]}") — true copy; new_arr=$old_arr only copies [0]
topic::linux::script::array::from-string  # IFS=: read -ra parts <<<"$PATH" — split string into array by delimiter; -a for array
topic::linux::script::array::from-command # mapfile -t lines < <(cmd) — read command output into array; -t strips newlines (bash 4+)
topic::linux::script::array::pass-to-function # must pass expanded: `fn "${arr[@]}"` then inside: local arr=("$@") — no true pass-by-reference
topic::linux::script::array::nameref      # declare -n ref=arr — nameref (bash 4.3+); real reference semantics; pass array name as string
```

---

### Control Flow

```
topic::linux::script::flow::if-then       # if cmd; then body; fi — runs body if cmd exit status is 0; `else` / `elif cmd; then` for branches
topic::linux::script::flow::if-semantics  # `if` tests EXIT STATUS of a command, not truth of a value — [ and [[ are commands too
topic::linux::script::flow::case          # case "$var" in pat1) ... ;; pat2) ... ;; *) default ;; esac — glob patterns, not regex
topic::linux::script::flow::case-fallthrough # ;& falls through to next pattern body; ;;& continues testing next patterns (bash 4+)
topic::linux::script::flow::case-patterns # case supports | for OR: a|b|c) ... ;; and extglob patterns with shopt -s extglob
topic::linux::script::flow::for-in        # for x in a b c; do ...; done — iterate over word list; quote "$@" / "${arr[@]}" for safety
topic::linux::script::flow::for-c-style   # for ((i=0; i<n; i++)); do ...; done — C-style arithmetic for loop
topic::linux::script::flow::for-glob      # for f in *.txt; do ...; done — iterate over matching files; combine with nullglob for empty-match safety
topic::linux::script::flow::while         # while cmd; do body; done — loops while cmd succeeds; while true; do for infinite
topic::linux::script::flow::until         # until cmd; do body; done — loops UNTIL cmd succeeds; opposite of while
topic::linux::script::flow::while-read    # while IFS= read -r line; do ...; done < file — idiomatic line-by-line file read
topic::linux::script::flow::break         # break — exit innermost loop; break N — exit N enclosing loops
topic::linux::script::flow::continue      # continue — skip to next iteration; continue N — skip N levels up
topic::linux::script::flow::select        # select x in options; do ...; done — generates a numbered menu prompt; rare in scripts, useful for CLIs
topic::linux::script::flow::logical-and-or # cmd1 && cmd2 — run cmd2 if cmd1 succeeded; cmd1 || cmd2 — run cmd2 if cmd1 failed
topic::linux::script::flow::sequence      # cmd1; cmd2 — run in order whatever the exit status (same as a newline); && / || make it conditional
```

---

### Test and Conditional Expressions

```
topic::linux::script::test::bracket       # [ expr ] — POSIX test; same as `test expr`; requires spaces around [ and ]; [ is a command
topic::linux::script::test::double-bracket # [[ expr ]] — bash keyword; no word splitting/globbing of variables; richer operators — preferred in bash
topic::linux::script::test::string-equal  # [ "$a" = "$b" ]  or  [[ $a == $b ]] — string equality; always quote $a in [
topic::linux::script::test::string-not-equal # [ "$a" != "$b" ]  or  [[ $a != $b ]] — string inequality
topic::linux::script::test::string-empty  # [ -z "$a" ] empty ; [ -n "$a" ] non-empty ; [[ -z $a ]] works without quotes
topic::linux::script::test::pattern-match # [[ $filename == *.txt ]] — glob match inside [[ ]]; RHS unquoted to be a pattern
topic::linux::script::test::regex-match   # [[ $str =~ ^[0-9]+$ ]] — regex match; captures in BASH_REMATCH[0..N]; regex UNquoted
topic::linux::script::test::numeric-compare # [ "$a" -eq "$b" ] POSIX; (( a == b )) — bash arithmetic; NEVER use -eq on strings
topic::linux::script::test::numeric-ops   # -eq -ne -lt -le -gt -ge — POSIX numeric; (( )) uses == != < <= > >=
topic::linux::script::test::file-exists   # [ -e path ] exists; -f regular file; -d directory; -L symlink; -s non-zero size
topic::linux::script::test::file-permissions # -r readable; -w writable; -x executable; -u setuid; -g setgid; -k sticky
topic::linux::script::test::file-compare  # [ file1 -nt file2 ] newer; -ot older; -ef same inode (hard links)
topic::linux::script::test::logical-and-or # [[ a && b ]] / [[ a || b ]] — inside [[ ]]; [ a -a b ] / [ a -o b ] — POSIX (avoid; obsolescent)
topic::linux::script::test::negation      # [ ! -f file ] / [[ ! -f file ]] / ! cmd — negate test
topic::linux::script::test::bracket-vs-double # [[ ]] has no word splitting, supports =~, &&, ||, <, > ; [ ] is portable to POSIX sh
```

---

### Functions

```
topic::linux::script::func::define        # name() { body; }  or  function name { body; } — both work; first is POSIX-compatible
topic::linux::script::func::arguments     # positional params inside function: $1 $2 ... "$@" — NOT script's argv (those are shadowed)
topic::linux::script::func::return        # `return N` — sets exit status 0-255; `return` alone returns last command's status
topic::linux::script::func::return-vs-echo # bash functions can't return strings — echo to stdout and capture with $(fn) ; reserve return for exit status
topic::linux::script::func::local         # `local var=x` — confine to function; WITHOUT local, variables leak to caller (dynamic scope)
topic::linux::script::func::local-gotcha  # `local x=$(cmd)` masks cmd's exit status — `local` is a command that always succeeds
topic::linux::script::func::global        # declare -g NAME — explicitly create/assign a global variable from inside a function
topic::linux::script::func::recursion     # bash supports recursion; limited by FUNCNEST (0 = unlimited); stack is small — avoid deep recursion
topic::linux::script::func::unset         # unset -f name — remove function definition; unset alone removes variable of same name first
topic::linux::script::func::export-f      # export -f name — make function visible to child bash processes (via environment)
topic::linux::script::func::source-library # . /path/to/lib.sh — common pattern: source a file of function definitions from a script
```

---

### Redirection and File Descriptors

```
topic::linux::script::redir::stdout       # cmd > file — redirect stdout, truncating file; 1> is the same (fd 1)
topic::linux::script::redir::stdout-append # cmd >> file — append stdout to file; creates if missing
topic::linux::script::redir::stderr       # cmd 2> file — redirect stderr; 2>> to append
topic::linux::script::redir::both         # cmd &> file  or  cmd > file 2>&1 — redirect both stdout and stderr; &> is bash, the other is POSIX
topic::linux::script::redir::order-matters # cmd > file 2>&1 (correct) vs cmd 2>&1 > file (stderr goes to terminal) — redirections apply L-to-R
topic::linux::script::redir::stdin        # cmd < file — read stdin from file
topic::linux::script::redir::dup-fd       # N>&M — duplicate fd M onto fd N; 2>&1 sends stderr wherever stdout currently goes
topic::linux::script::redir::close-fd     # N>&- closes fd N for writing; N<&- closes for reading
topic::linux::script::redir::null-device  # cmd > /dev/null — discard stdout; cmd 2>/dev/null discard stderr; cmd &>/dev/null silences entirely
topic::linux::script::redir::exec-fd      # exec 3> file — open fd 3 for writing for the rest of the script; exec 3>&- closes it
topic::linux::script::redir::exec-swap    # exec > log 2>&1 — redirect the SCRIPT's own stdout+stderr to a log file for all subsequent commands
topic::linux::script::redir::tee-split    # cmd | tee file — write to file AND stdout; tee -a appends; common for logging while watching
topic::linux::script::redir::noclobber    # `set -o noclobber` prevents > from overwriting existing files; >| forces override
topic::linux::script::redir::read-write   # cmd <> file — open file for both reading and writing on fd 0; rare, useful for TCP sockets via /dev/tcp
topic::linux::script::redir::dev-tcp      # bash's /dev/tcp/host/port and /dev/udp/host/port — pseudo-devices for network I/O (bash feature, not a real file)
```

---

### Here-Documents and Here-Strings

```
topic::linux::script::heredoc::basic      # cmd <<EOF ... EOF — feeds lines between markers as stdin; closing EOF must start at column 0 (unless <<-)
topic::linux::script::heredoc::quoted-delim # cmd <<'EOF' — single-quoting delimiter INHIBITS expansion inside; use for literal templates
topic::linux::script::heredoc::dash-indent # cmd <<-EOF — strips LEADING TABS (not spaces!) from each line, so closing tag can be indented
topic::linux::script::heredoc::write-file # cat > file <<EOF ... EOF — common idiom to write a multi-line file in-place
topic::linux::script::heredoc::expansions # unquoted delimiter: $var, $(cmd), \ are interpreted inside — use for templates that need substitution
topic::linux::script::herestring::basic   # cmd <<< "string" — here-string; feeds the string as stdin; convenient for read and grep
topic::linux::script::herestring::use-cases # read -r var <<< "$input"  ;  grep pat <<< "$var"  ;  bc <<< "$expr" — avoids echo | pipe
```

---

### Pipes and Pipelines

```
topic::linux::script::pipe::basic         # cmd1 | cmd2 — stdout of cmd1 is stdin of cmd2; pipeline runs in subshells (gotcha for variable assignments)
topic::linux::script::pipe::exit-status   # pipeline exit status is LAST command's by default — early failures silently lost
topic::linux::script::pipe::pipefail      # set -o pipefail — pipeline fails if ANY command in it fails; critical for robust error handling
topic::linux::script::pipe::pipestatus    # ${PIPESTATUS[@]} — array of exit statuses of each command in the last pipeline
topic::linux::script::pipe::subshell-loss # `cmd | while read x; do count=$((count+1)); done` — count lost; while runs in subshell. Fix: process substitution or lastpipe
topic::linux::script::pipe::lastpipe      # `shopt -s lastpipe` + set +m — last pipeline command runs in current shell; avoids subshell variable loss
topic::linux::script::pipe::sponge        # pipe into intermediate file or `moreutils sponge` — avoid truncating a file you're also reading
topic::linux::script::pipe::ampersand-pipe # cmd1 |& cmd2 — pipe both stdout and stderr of cmd1 into cmd2 (bash 4+); equivalent to 2>&1 |
```

---

### Signals and Traps

```
topic::linux::script::signal::common      # SIGINT (Ctrl-C, 2), SIGTERM (15, default kill), SIGKILL (9, uncatchable), SIGHUP (1, terminal hangup)
topic::linux::script::signal::trap-basic  # trap 'cmd' SIGNAL — run cmd when signal received; trap - SIGNAL resets to default
topic::linux::script::signal::trap-exit   # trap 'cleanup' EXIT — run cleanup when script exits for any reason (normal, error, or signal)
topic::linux::script::signal::trap-err    # trap 'on_error $LINENO' ERR — run on any unhandled non-zero exit (requires set -e semantics)
topic::linux::script::signal::trap-debug  # trap 'echo $BASH_COMMAND' DEBUG — run before every command; powerful for tracing
topic::linux::script::signal::trap-return # trap 'cmd' RETURN — run when a function or sourced script returns
topic::linux::script::signal::cleanup-idiom # trap 'rm -f "$tmp"' EXIT ; tmp=$(mktemp) — guarantee temp-file cleanup on any exit path
topic::linux::script::signal::ignore      # trap '' SIGNAL — ignore signal entirely; empty string, not dash
topic::linux::script::signal::reset       # trap - SIGNAL — reset to default handler
topic::linux::script::signal::kill-builtin # kill -l lists signals; kill -9 PID; kill -SIGTERM PID; trap numbers and names both work
topic::linux::script::signal::uncatchable # SIGKILL (9) and SIGSTOP (19) cannot be trapped or ignored — always do their job
```

---

### Error Handling

```
topic::linux::script::error::errexit      # set -e / set -o errexit — exit immediately on any command with non-zero exit status
topic::linux::script::error::errexit-gotchas # set -e disabled in: `cmd || fallback`, if/while conditions, commands in pipeline except last; surprises are many
topic::linux::script::error::nounset      # set -u / set -o nounset — error on using unset variable; use ${var:-default} to bypass intentionally
topic::linux::script::error::pipefail     # set -o pipefail — pipeline fails if any stage fails; pairs with set -e for pipeline error propagation
topic::linux::script::error::strict-mode  # `set -euo pipefail` at script top + `IFS=$'\n\t'` — Aaron Maxwell's "unofficial strict mode"
topic::linux::script::error::trap-err     # trap 'on_err $? $LINENO' ERR — run cleanup/logging on any unhandled error; complements set -e
topic::linux::script::error::exit-codes   # reserve specific codes: 1 general, 2 usage, 126 not executable, 127 not found, 128+N killed by signal N
topic::linux::script::error::fail-fast    # `cmd || { echo "failed" >&2; exit 1; }` — explicit failure with message to stderr
topic::linux::script::error::check-then-use # [ -f "$file" ] || { echo "missing: $file" >&2; exit 1; } — validate preconditions explicitly
topic::linux::script::error::stderr-redirect # echo "error: ..." >&2 — send error messages to stderr, not stdout; preserves pipelines
topic::linux::script::error::try-catch-idiom # `cmd && ok || fail` is NOT try/catch — fails if ok exits non-zero; use `if cmd; then ...; else ...; fi`
topic::linux::script::error::subshell-exit # errexit in ( ) subshell exits only the subshell; use `|| exit` on the whole group to propagate
```

---

### Debugging and Tracing

```
topic::linux::script::debug::xtrace       # set -x / bash -x — print each command before execution with PS4 prefix; set +x to disable
topic::linux::script::debug::verbose      # set -v / bash -v — print each line as read (before expansion); less useful than -x
topic::linux::script::debug::noexec       # bash -n script.sh — parse but don't execute; syntax check only
topic::linux::script::debug::ps4          # PS4='+${BASH_SOURCE}:${LINENO}:${FUNCNAME[0]:-main}: ' — customize xtrace prefix for useful debug output
topic::linux::script::debug::bash-xtracefd # exec {BASH_XTRACEFD}>debug.log — redirect set -x output to a file, not stderr
topic::linux::script::debug::lineno       # $LINENO — current line number in script or function; useful in error messages
topic::linux::script::debug::funcname     # ${FUNCNAME[@]} — call stack as array; FUNCNAME[0] is current function, [1] caller, etc.
topic::linux::script::debug::bash-source  # ${BASH_SOURCE[@]} — source file stack; BASH_SOURCE[0] = current file (vs $0 which is entry script)
topic::linux::script::debug::caller       # caller N — print line + function + source N frames up the call stack
topic::linux::script::debug::shellcheck   # shellcheck script.sh — static analysis tool catches most common bash bugs; treat warnings as errors
```

---

### Set and Shopt Options

```
topic::linux::script::opt::set-vs-shopt   # `set -o` toggles POSIX shell options; `shopt` toggles bash-specific options — different namespaces
topic::linux::script::opt::set-errexit    # set -e / set -o errexit — exit on any error
topic::linux::script::opt::set-nounset    # set -u / set -o nounset — error on unset variables
topic::linux::script::opt::set-pipefail   # set -o pipefail — propagate pipeline failures
topic::linux::script::opt::set-xtrace     # set -x / set -o xtrace — command tracing
topic::linux::script::opt::set-noclobber  # set -C / set -o noclobber — > won't overwrite; use >| to force
topic::linux::script::opt::set-noglob     # set -f / set -o noglob — disable pathname expansion globally
topic::linux::script::opt::shopt-globstar # shopt -s globstar — enable ** recursive glob
topic::linux::script::opt::shopt-extglob  # shopt -s extglob — enable ?() *() +() @() !() extended globs
topic::linux::script::opt::shopt-nullglob # shopt -s nullglob — non-matching glob → empty, not literal
topic::linux::script::opt::shopt-failglob # shopt -s failglob — non-matching glob is an error
topic::linux::script::opt::shopt-nocasematch # shopt -s nocasematch — case-insensitive matching in [[ ]] and case
topic::linux::script::opt::shopt-inherit-errexit # shopt -s inherit_errexit — subshells inherit -e (bash 4.4+); plugs a classic strict-mode leak
topic::linux::script::opt::show-current   # set +o — prints current set options in reusable form; shopt -p prints shopt options
```

---

### Argument and Option Parsing

```
topic::linux::script::args::positional    # "$@" — all args; $1 $2 ...; $# — count; always quote "$@" when forwarding to other commands
topic::linux::script::args::shift         # shift — drop $1; shift N — drop N positional parameters; used to iterate through args
topic::linux::script::args::double-dash   # -- — end of options marker; `rm -- "$file"` treats -anything as literal filename
topic::linux::script::args::getopts       # built-in getopts "ab:c" opt; case $opt in a) ...;; b) arg=$OPTARG ;; esac — short opts only, POSIX
topic::linux::script::args::getopts-colon # trailing : in spec = silent error mode (handle ? and : yourself); leading : same for each opt
topic::linux::script::args::getopts-optarg # $OPTARG — argument to option that takes one; $OPTIND — next arg index (shift $((OPTIND-1)) after loop)
topic::linux::script::args::getopt-long   # external `getopt` (GNU) supports long options --foo ; NOT portable to BSD getopt ; distinct from builtin getopts
topic::linux::script::args::while-case    # `while [[ $# -gt 0 ]]; do case $1 in --foo) ... ;; esac; shift; done` — manual long-opt parser
topic::linux::script::args::default-value # : "${VAR:=default}" — sets VAR if unset; common argument-defaulting idiom at top of functions
topic::linux::script::args::required-check # : "${REQ:?REQ must be set}" — fail fast if required env var or arg is missing
```

---

### Built-in Commands

```
topic::linux::script::builtin::echo       # echo — prints args separated by space + newline; -n no newline, -e interpret escapes; behavior differs across shells
topic::linux::script::builtin::printf     # printf — POSIX, portable, format-string driven; ALWAYS prefer over echo for anything non-trivial
topic::linux::script::builtin::printf-format # printf '%s\n' "$var" — safest echo replacement; %s string, %d int, %q shell-quoted, %b with escapes
topic::linux::script::builtin::printf-reuse # printf '%s\n' "${arr[@]}" — format string reused for each arg; handy for printing arrays one-per-line
topic::linux::script::builtin::read       # read -r var — read a line from stdin; -r prevents backslash mangling; -a array; -p prompt; -t timeout; -s silent
topic::linux::script::builtin::read-ifs   # IFS= read -r line — preserves leading/trailing whitespace; the canonical safe line-read
topic::linux::script::builtin::eval       # eval "$cmd" — re-parse and execute a string as shell code; EXTREMELY DANGEROUS — injection risk, avoid when possible
topic::linux::script::builtin::exec       # exec cmd — replace current shell with cmd (no return); exec >file redirects fds for remainder of script
topic::linux::script::builtin::command    # command -v foo — portable check if command exists; command foo bypasses aliases/functions
topic::linux::script::builtin::type       # type -t foo returns builtin/function/alias/keyword/file; type -a foo lists all matches in PATH order
topic::linux::script::builtin::hash       # hash — shows cached command locations; hash -r clears cache after PATH or installation changes
topic::linux::script::builtin::builtin    # builtin foo — call the builtin even if a function of same name exists (bypass user override)
topic::linux::script::builtin::wait       # wait [PID] — wait for background job to finish; wait alone waits for all; returns exit status of target
topic::linux::script::builtin::jobs       # jobs — list background jobs; %1 refers to job 1; kill %1 ; fg %1 bg %1
topic::linux::script::builtin::true-false # true exits 0; false exits 1; useful in infinite loops `while true` and as no-op placeholders
topic::linux::script::builtin::colon      # `:` is the null command — always returns 0; useful as placeholder, for parameter expansion side effects
topic::linux::script::builtin::time       # time cmd — measures real/user/sys time; different from /usr/bin/time — shell keyword, not external
topic::linux::script::builtin::mapfile-readarray # mapfile -t arr < file  (alias: readarray) — read file into array, one line per element (bash 4+)
```

---

### Environment and Portability

```
topic::linux::script::env::path           # PATH — colon-separated list of directories searched for executables; order matters
topic::linux::script::env::ifs            # IFS — Internal Field Separator; default $' \t\n' ; controls word splitting of unquoted expansions
topic::linux::script::env::ifs-strict     # IFS=$'\n\t' — scripting best practice; excludes space so filenames-with-spaces survive word splitting
topic::linux::script::env::home-user      # HOME, USER, LOGNAME — standard identity vars; SHELL current login shell, not necessarily running shell
topic::linux::script::env::lang-lc        # LANG, LC_ALL, LC_CTYPE — locale; `LC_ALL=C` disables multibyte handling, makes sort/grep/awk faster and ASCII-only
topic::linux::script::env::pwd-oldpwd     # PWD — current dir; OLDPWD — previous dir; `cd -` switches between them
topic::linux::script::env::bash-version   # BASH_VERSION string; BASH_VERSINFO array for machine-readable major/minor; feature-check before using 4+ features
topic::linux::script::env::portability-posix # for POSIX sh portability: no [[ ]], no (( )), no arrays, no $'...', no process substitution, no `local`
topic::linux::script::env::portability-bashisms # shellcheck flags bashisms when shebang is #!/bin/sh ; dash on Debian/Ubuntu is strict POSIX, unlike bash
topic::linux::script::env::macos-bash     # macOS ships bash 3.2 (GPLv2); no associative arrays, no mapfile, no ${var,,} — install bash 5 via Homebrew if needed
topic::linux::script::env::busybox-sh     # BusyBox sh (Alpine, embedded): subset of POSIX + few extensions; test scripts against it for container portability
```

---

### Safe Scripting Patterns

```
topic::linux::script::safe::strict-mode   # set -euo pipefail ; IFS=$'\n\t' — the standard opening of any serious bash script
topic::linux::script::safe::shebang-env   # #!/usr/bin/env bash — finds bash in PATH; portable across Linux, macOS, BSD where /bin/bash may vary
topic::linux::script::safe::quote-everything # always "$var" — the single biggest source of bash bugs is unquoted expansions meeting filenames with spaces
topic::linux::script::safe::readonly-constants # readonly SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd) — robust script-dir detection
topic::linux::script::safe::mktemp        # tmp=$(mktemp) or tmpdir=$(mktemp -d) — never construct /tmp/$$ by hand; mktemp is atomic + safe
topic::linux::script::safe::trap-cleanup  # trap 'rm -rf "$tmpdir"' EXIT — guarantees cleanup whether script succeeds, fails, or is interrupted
topic::linux::script::safe::usage-function # `usage() { cat <<EOF >&2 ... EOF ; exit 2; }` — stderr, exit 2 for usage errors, heredoc for formatting
topic::linux::script::safe::main-function # wrap script body in `main() { ... }; main "$@"` — enables testing, keeps script-level vars scoped
topic::linux::script::safe::shellcheck-ci # run shellcheck in CI — catches SC2086 (unquoted), SC2034 (unused), SC2046 (word split), and dozens more
topic::linux::script::safe::shfmt         # shfmt — canonical formatter; `shfmt -i 2 -bn -ci -d` standard flags; pair with shellcheck
topic::linux::script::safe::bash-strict-set # set -Eeuo pipefail — capital E makes ERR trap work inside functions/subshells (inherit ERR)
topic::linux::script::safe::double-dash-separator # rm -- "$file" ; printf -- '%s\n' "$x" — guards against filenames or values starting with -
topic::linux::script::safe::avoid-eval    # eval is code injection waiting to happen; use arrays, namerefs, or declare -g instead
topic::linux::script::safe::avoid-parsing-ls # `for f in $(ls)` breaks on spaces/newlines; use `for f in *` or find -print0 + xargs -0 / mapfile
```

---

### Practical Patterns

Reusable bash idioms worth encoding as cards. Each is a common task with a canonical safe form.

```
topic::linux::script::pattern::script-dir # SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd) — robust absolute path to the script
topic::linux::script::pattern::read-file-lines # while IFS= read -r line; do ...; done < "$file" — safely iterate file lines, preserving whitespace
topic::linux::script::pattern::null-delimited-loop # find . -print0 | while IFS= read -r -d '' f; do ...; done — handle filenames with any character
topic::linux::script::pattern::require-command # command -v foo >/dev/null || { echo "need foo" >&2; exit 1; } — fail fast if dependency missing
topic::linux::script::pattern::require-root # [[ $EUID -eq 0 ]] || { echo "run as root" >&2; exit 1; } — guard privileged script
topic::linux::script::pattern::prompt-yes-no # read -rp "proceed? [y/N] " ans ; [[ $ans =~ ^[Yy]$ ]] || exit 0 — confirmation prompt
topic::linux::script::pattern::retry-with-backoff # for i in 1 2 4 8; do cmd && break; sleep "$i"; done — exponential backoff retry loop
topic::linux::script::pattern::log-with-timestamp # log() { printf '%(%Y-%m-%dT%H:%M:%S%z)T %s\n' -1 "$*"; } — printf date format, no external date call
topic::linux::script::pattern::dry-run-flag # DRY_RUN=${DRY_RUN:-0} ; run() { ((DRY_RUN)) && echo "+ $*" || "$@"; } — optional --dry-run mode
topic::linux::script::pattern::parse-ini  # use bash-native parsing or `source config.env` if you control format; for real INI use a tool
topic::linux::script::pattern::url-encode # printf '%s' "$s" | jq -sRr @uri — delegate URL encoding to jq; pure-bash is verbose and error-prone
topic::linux::script::pattern::json-with-jq # prefer `jq -r '.field'` over grep/sed for JSON — never try to parse JSON with regex
topic::linux::script::pattern::array-contains # [[ " ${arr[*]} " == *" $needle "* ]] — quick membership test; quote-pad to avoid prefix matches
topic::linux::script::pattern::dedupe-preserve-order # awk '!seen[$0]++' — remove duplicate lines preserving order; sort -u loses order
topic::linux::script::pattern::lockfile   # exec 200>"$lock" ; flock -n 200 || exit 1 — single-instance script via flock on an open fd
topic::linux::script::pattern::background-parallel # for x in "${items[@]}"; do process "$x" & done ; wait — simple fan-out; use xargs -P for back-pressure
topic::linux::script::pattern::tempfile-per-run # tmp=$(mktemp) ; trap 'rm -f "$tmp"' EXIT — scoped temp file that is cleaned up deterministically
topic::linux::script::pattern::source-guard # [[ ${BASH_SOURCE[0]} != "$0" ]] && return 0 || true — distinguish sourced vs executed to skip main when sourced
topic::linux::script::pattern::find-replace-file # sed -i.bak 's/old/new/g' file — portable in-place edit with backup; GNU and BSD disagree on -i without arg
topic::linux::script::pattern::safe-rm-rf # [[ -n $dir && $dir != / ]] && rm -rf -- "$dir" — paranoid guard before rm -rf on a variable
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Linux

Linux decks cluster hard at `bloom::remember` (which flag does X?) and starve
`bloom::apply` (compose the pipeline / write the unit file) and
`bloom::analyze` (diagnose the failing system). Real administration happens
at levels 3–4. Three gaps dominate:

1. **Composition** — knowing `find`, `xargs`, and `sed` separately but being
   unable to produce `find . -name '*.conf' -print0 | xargs -0 sed -i.bak
   's/old/new/g'` from memory under pressure. Encode `::recipe::` and `::pattern::` tags as
   `bloom::apply` cards.
2. **Diagnosis** — mapping a symptom (port in use, disk full but `du`
   disagrees, service won't start) to the right *sequence* of tools. Encode
   `tshoot::*`, `::trouble::*`, `::gotchas`, and `::semantics` tags as `bloom::analyze` cards.
3. **Tool selection** — `grep` vs `rg`, `tr` vs `sed y///`, cron vs systemd
   timer, `scp` vs `rsync`, kill -TERM vs -9. Encode the `::vs-*` and
   tradeoff tags as `bloom::evaluate` cards.

Cron expressions show the same gap: decks stop at "which field is the hour?", while the practitioner skill is
predicting exactly when an expression fires — `*/20` is a wall-clock match, not an interval, and restricting both
day-of-month and day-of-week gives an OR. Encode `cron::domdow::*`, `cron::char::step-alignment`, and `cron::tz::dst-*`
as `bloom::analyze` cards, and `cron::impl::choose` (cron vs anacron vs systemd timer vs managed cron) as
`bloom::evaluate`.

| Level               | Example card type                                                                                                                                                             |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `chmod 4755` set? Which `ss` flags list listening TCP sockets with owning processes?                                                                                |
| `bloom::understand` | Why does `usermod -G wheel user` without `-a` lock the user out of their other groups? Why does `wc -l` undercount a file without a trailing newline?                         |
| `bloom::apply`      | Write a one-liner that finds every `.log` older than 30 days under `/var/log` and deletes it safely. Write a systemd service that restarts on failure after the network is up |
| `bloom::analyze`    | `systemctl start app` fails instantly. List the commands you run, in order, and what each rules out. `df` says the disk is full but `du` finds nothing — explain              |
| `bloom::evaluate`   | A nightly backup must copy 400 GB to a remote host over an unreliable link. Compare `scp`, `tar \| ssh`, and `rsync`; choose and justify                                      |
