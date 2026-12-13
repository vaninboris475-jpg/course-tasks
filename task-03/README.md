# Задание 3. Arch Linux, RAID1 и UEFI

Ставим Arch Linux вручную в QEMU. Подключаем два виртуальных диска qcow2 по 20 ГиБ через VirtIO. Для начала используем SeaBIOS, потом переключаем ВМ на OVMF. Задаём серийные номера `arch03-a` и `arch03-b`.

## Установка

Создаём два пустых образа командой `qemu-img create -f qcow2 arch03-a.qcow2 20G` и аналогичной командой для B. Запускаем QEMU с SeaBIOS и официальным ISO Arch Linux. На Windows запускаем из каталога с образами и QEMU.

```powershell
$qemu = './portable/qemu-system-x86_64.exe'
$vm = @('-L','portable/share','-machine','q35,accel=tcg','-cpu','max','-m','2560','-smp','2')
$a = @('-drive','file=arch03-a.qcow2,if=none,id=da,format=qcow2',
       '-device','virtio-blk-pci,drive=da,serial=arch03-a,addr=0x5')
$b = @('-drive','file=arch03-b.qcow2,if=none,id=db,format=qcow2',
       '-device','virtio-blk-pci,drive=db,serial=arch03-b,addr=0x6')
& $qemu @vm @a @b -drive file=archlinux.iso,media=cdrom,readonly=on -boot d
```

Загружаемся с ISO. Перед разметкой сверяем размеры и серийные номера. На обоих дисках создаём таблицу разделов GPT. Первый раздел выделяем под Legacy GRUB, второй форматируем в FAT32 для UEFI, третий добавляем в RAID1.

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

В `/etc/mkinitcpio.conf` задаём следующие параметры.

```bash
MODULES=(virtio_pci virtio_blk raid1 ext4)
HOOKS=(base udev autodetect modconf block mdadm_udev raid1_degraded filesystems keyboard fsck)
```

При первом запуске с одним диском дошли до ядра, но не смогли смонтировать корень. Добавляем хук в initramfs. Дожидаемся завершения работы udev и запускаем массив до проверки ext4.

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

Корень и `/boot` держим на RAID1. Оба ESP монтируем вручную при настройке GRUB.

## Переключение на UEFI

Проверяем запуск без ISO командой `& $qemu @vm @a @b`. Выключаем ВМ и запускаем её через OVMF с отдельным файлом NVRAM.

```powershell
Copy-Item portable/share/edk2-i386-vars.fd vars.fd  # один раз на новую ВМ
$efi = @('-drive','if=pflash,format=raw,readonly=on,file=portable/share/edk2-x86_64-code.fd',
         '-drive','if=pflash,format=raw,file=vars.fd')
& $qemu @vm @a @b @efi
```

После первой загрузки через `EFI/BOOT/BOOTX64.EFI` добавляем две записи о загрузчиках внутри ВМ.

```bash
efibootmgr -c -d /dev/vdb -p 2 -L Arch-B -l '\EFI\Arch-B\grubx64.efi'
efibootmgr -c -d /dev/vda -p 2 -L Arch-A -l '\EFI\Arch-A\grubx64.efi'
efibootmgr -v
```

## Проверка

Чтобы проверить отказ диска, выключаем ВМ через `systemctl poweroff` и запускаем QEMU с одним аргументом диска: `@b` или `@a`. Внутри ВМ проверяем `grep -H . /sys/block/vd*/serial`, `findmnt -no SOURCE,FSTYPE /`, `efibootmgr -v` и `cat /proc/mdstat`. С одним диском можем увидеть `vda` и для A, и для B. Поэтому смотрим на серийный номер и состояние массива.

При запуске только с B записываем строку `arch03-written-with-disk-b` в `/root/raid-check`, выполняем `sync` и выключаем ВМ. Возвращаем A. Если массив сам его не подхватил, сверяем серийные номера и выполняем `mdadm /dev/md0 --re-add /dev/vda3 || mdadm /dev/md0 --add /dev/vda3`. Ждём `[UU]`, отсутствия строки `recovery` и значения `idle` в `/sys/block/md0/md/sync_action`. Читаем контрольный файл. Повторяем проверку только с A и возвращаем B через `/dev/vdb3`.

### Фрагменты вывода ВМ

| Запуск | Корневая ФС | Состояние RAID1 |
|---|---|---|
| SeaBIOS, A и B | `/dev/md0 ext4` | `[2/2] [UU]` |
| OVMF, только B, серийный номер `arch03-b` | `/dev/md0 ext4` | `[2/1] [_U]` |
| OVMF, после возврата A | `/dev/md0 ext4` | `[2/2] [UU]` |
| OVMF, только A, серийный номер `arch03-a` | `/dev/md0 ext4` | `[2/1] [U_]` |
| OVMF, после возврата B | `/dev/md0 ext4` | `[2/2] [UU]` |

В контрольном файле видим строку `arch03-written-with-disk-b` после возврата A, при загрузке только с A и после возврата B. После обеих пересборок видим `idle` в `sync_action`. Запуск с одним A и возврат B проверяем на отдельных слоях qcow2 с копией NVRAM и отключённой сетью.

```text
BootCurrent: 0009
Boot0008* Arch-B HD(2,GPT,92859461-e32d-467f-8666-5e98f4778f60,0x1000,0x200000)/\EFI\Arch-B\grubx64.efi
Boot0009* Arch-A HD(2,GPT,57da94f8-167a-4d9c-aa35-de27b3e547ef,0x1000,0x200000)/\EFI\Arch-A\grubx64.efi
```

При загрузке только с B видим `BootCurrent: 0008`.

![Загрузка в SeaBIOS, отказ диска A и восстановление RAID1](raid-console.png)

Фрагменты сохранённых журналов QEMU.
