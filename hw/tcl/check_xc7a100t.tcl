# Kiểm tra Vivado 2023.1 hỗ trợ XC7A100T (T1.3, D1)
# Chạy từ thư mục gốc repo:
#   vivado -mode batch -nojournal -nolog -source hw/tcl/check_xc7a100t.tcl
# Không tạo bitstream (chưa có XDC đầy đủ); chỉ synth + opt + place + route
# để xác nhận license Synthesis/Implementation cho xc7a100t.

set script_dir [file dirname [file normalize [info script]]]
set root_dir   [file normalize [file join $script_dir .. ..]]
set part       "xc7a100tcsg324-1"
set build_dir  [file join $root_dir reports vivado_t1_3]
file mkdir $build_dir

create_project -in_memory -part $part
puts "VIVADO_PART_CHECK: [get_parts $part]"
read_verilog [file join $root_dir rtl cmul_smoke.v]
synth_design -top cmul_smoke -part $part
opt_design
place_design
route_design
report_utilization -file [file join $build_dir utilization.rpt]
report_timing_summary -file [file join $build_dir timing.rpt]
puts "VIVADO_T1_3_CHECK_OK"
