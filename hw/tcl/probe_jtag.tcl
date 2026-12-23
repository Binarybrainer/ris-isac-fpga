# Kiểm tra board qua JTAG (chỉ đọc, không lập trình bitstream).
# Chạy từ thư mục gốc repo:
#   vivado -mode batch -nojournal -nolog -source hw/tcl/probe_jtag.tcl

open_hw_manager
connect_hw_server -allow_non_jtag

set targets [get_hw_targets]
puts "JTAG_TARGETS: $targets"
if {[llength $targets] == 0} {
    error "Không tìm thấy JTAG target nào"
}

foreach target $targets {
    current_hw_target $target
    if {[catch {open_hw_target} err]} {
        puts "JTAG_OPEN_TARGET_ERR $target: $err"
        continue
    }
    puts "JTAG_TARGET_OPEN: $target"
    set devices [get_hw_devices]
    puts "JTAG_DEVICES: $devices"
    foreach dev $devices {
        current_hw_device $dev
        puts "JTAG_DEVICE: $dev PART=[get_property PART $dev] IDCODE=[get_property IDCODE $dev]"
    }
    close_hw_target
}

disconnect_hw_server
close_hw_manager
puts "JTAG_PROBE_DONE"
