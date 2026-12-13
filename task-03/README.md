# Задание 3. Arch Linux, RAID1 и UEFI

Arch Linux установлен вручную в QEMU на два файла qcow2 по 20 ГиБ. SeaBIOS и OVMF — прошивки гостевой машины. ВМ получает только виртуальные диски VirtIO с серийными номерами `arch03-a` и `arch03-b`.

## Установка

Создайте два пустых образа командой `qemu-img create -f qcow2 arch03-a.qcow2 20G` и аналогичной командой для B. Запустите QEMU с SeaBIOS и официальным ISO Arch Linux. На хосте Windows из каталога с образами и QEMU:

```powershell
$qemu = './portable/qemu-system-x86_64.exe'
$vm = @('-L','portable/share','-machine','q35,accel=tcg','-cpu','max','-m','2560','-smp','2')
$a = @('-drive','file=arch03-a.qcow2,if=none,id=da,format=qcow2',
       '-device','virtio-blk-pci,drive=da,serial=arch03-a,addr=0x5')
$b = @('-drive','file=arch03-b.qcow2,if=none,id=db,format=qcow2',
       '-device','virtio-blk-pci,drive=db,serial=arch03-b,addr=0x6')
& $qemu @vm @a @b -drive file=archlinux.iso,media=cdrom,readonly=on -boot d
```

Следующие команды выполняются в Arch Linux с установочного ISO. Перед разметкой сверьте размеры и серийные номера. На каждом GPT-диске раздел 1 отведён для Legacy GRUB, раздел 2 — отдельный ESP в FAT32, раздел 3 входит в зеркало.

```bash
lsblk -o NAME,SIZE,TYPE,SERIAL
grep -H . /sys/block/vd*/serial
for d in /dev/vda /dev/vdb; do
    sgdisk -n 1:0:+1M -t 1:ef02 -n 2:0:+1G -t 2:ef00 -n 3:0:0 -t 3:fd00 "$d"
    mkfs.fat -F32 "${d}2"
done
mdadm --create /dev/md0 --level=1 --raid-devices=2 --metadata=1.2 --run /dev/vda3 /dev/vdb3
mkfs.ext4 /dev/md0
mount /dev/md0 /mnt
pacstrap -K /mnt base linux mdadm grub efibootmgr dosfstools
genfstab -U /mnt > /mnt/etc/fstab
mdadm --detail --scan > /mnt/etc/mdadm.conf
arch-chroot /mnt
echo arch-raid > /etc/hostname
passwd
```

В `/etc/mkinitcpio.conf` задайте:

```bash
MODULES=(virtio_pci virtio_blk raid1 ext4)
HOOKS=(base udev autodetect modconf block mdadm_udev raid1_degraded filesystems keyboard fsck)
```

На первом запуске с одним диском GRUB загрузил ядро, но `/dev/md0` оставался неактивным до проверки ext4. Хук дожидается udev и запускает найденный массив до монтирования корня.

```bash
install -d /etc/initcpio/{install,hooks}
cat > /etc/initcpio/install/raid1_degraded <<'EOF'
build() { add_runscript; }
EOF
cat > /etc/initcpio/hooks/raid1_degraded <<'EOF'
run_hook() {
    udevadm settle
    if [ -r /sys/block/md0/md/array_state ] &&
       [ "$(cat /sys/block/md0/md/array_state)" = inactive ]; then
        mdadm --run /dev/md0
    fi
}
EOF
mkinitcpio -P
grub-install --target=i386-pc /dev/vda
grub-install --target=i386-pc /dev/vdb
grub-mkconfig -o /boot/grub/grub.cfg
mkdir -p /efi
for n in a b; do
    mount "/dev/vd${n}2" /efi
    grub-install --target=x86_64-efi --efi-directory=/efi --bootloader-id="Arch-${n^^}" --no-nvram
    grub-install --target=x86_64-efi --efi-directory=/efi --removable --no-nvram
    umount /efi
done
exit
umount -R /mnt
poweroff
```

Корень и `/boot` находятся на RAID1. Оба ESP монтируются вручную только при обслуживании GRUB.

## Переключение на UEFI

Проверьте запуск без ISO командой `& $qemu @vm @a @b`. Выключите гостя и запустите его через OVMF с отдельным файлом NVRAM.

```powershell
Copy-Item portable/share/edk2-i386-vars.fd vars.fd  # один раз на новую ВМ
$efi = @('-drive','if=pflash,format=raw,readonly=on,file=portable/share/edk2-x86_64-code.fd',
         '-drive','if=pflash,format=raw,file=vars.fd')
& $qemu @vm @a @b @efi
```

После первой загрузки через `EFI/BOOT/BOOTX64.EFI` зарегистрируйте оба загрузчика внутри гостя.

```bash
efibootmgr -c -d /dev/vdb -p 2 -L Arch-B -l '\EFI\Arch-B\grubx64.efi'
efibootmgr -c -d /dev/vda -p 2 -L Arch-A -l '\EFI\Arch-A\grubx64.efi'
efibootmgr -v
```

## Проверка

Для имитации отказа выключайте гостя через `systemctl poweroff` и запускайте QEMU с одним аргументом диска: `@b` или `@a`. В госте проверьте `grep -H . /sys/block/vd*/serial`, `findmnt -no SOURCE,FSTYPE /`, `efibootmgr -v` и `cat /proc/mdstat`. С одним диском имя `vda` зависит от порядка обнаружения. Серийный номер и состояние массива указывают, какой участник остался.

При запуске только с B запишите строку `arch03-written-with-disk-b` в `/root/raid-check`, выполните `sync` и выключите гостя. Верните A. Если он не добавился автоматически, после сверки серийных номеров выполните `mdadm /dev/md0 --re-add /dev/vda3 || mdadm /dev/md0 --add /dev/vda3`. Дождитесь `[UU]`, отсутствия строки `recovery` и значения `idle` в `/sys/block/md0/md/sync_action`. Проверьте содержимое файла. Затем повторите проверку только с A и верните B аналогично, используя `/dev/vdb3`.

### Фрагменты вывода ВМ

| Запуск | Корневая ФС | Состояние RAID1 |
|---|---|---|
| SeaBIOS, A и B | `/dev/md0 ext4` | `[2/2] [UU]` |
| OVMF, только B, серийный номер `arch03-b` | `/dev/md0 ext4` | `[2/1] [_U]` |
| OVMF, после возврата A | `/dev/md0 ext4` | `[2/2] [UU]` |
| OVMF, только A, серийный номер `arch03-a` | `/dev/md0 ext4` | `[2/1] [U_]` |
| OVMF, после возврата B | `/dev/md0 ext4` | `[2/2] [UU]` |

Контрольный файл содержал `arch03-written-with-disk-b` после возврата A, при загрузке только с A и после возврата B. После обеих пересборок `sync_action` имел значение `idle`. Для продолжения проверки использованы отдельные qcow2-слои с базовыми образами в режиме чтения, копия файла OVMF NVRAM и запуск QEMU с `-nic none`.

```text
BootCurrent: 0009
Boot0008* Arch-B HD(2,GPT,92859461-e32d-467f-8666-5e98f4778f60,0x1000,0x200000)/\EFI\Arch-B\grubx64.efi
Boot0009* Arch-A HD(2,GPT,57da94f8-167a-4d9c-aa35-de27b3e547ef,0x1000,0x200000)/\EFI\Arch-A\grubx64.efi
```

При загрузке только с B `BootCurrent: 0008`.

[Условие задания](https://phys-dev.github.io/soft-dev-book/practicum/booting-linux-task.html) · [Процесс загрузки](https://phys-dev.github.io/soft-dev-book/linux/booting.html) · [Файловые системы](https://phys-dev.github.io/soft-dev-book/linux/filesystems.html) · [Установка Arch Linux](https://phys-dev.github.io/soft-dev-book/linux/install-arch-linux.html)
