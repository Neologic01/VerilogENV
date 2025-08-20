log_dir="/project/cadscripts/NeoLogicRoot/verilog_project/mul_project/mul_8/logs"
working_dir="/project/cadscripts/NeoLogicRoot/VerilogENV/mul_project/mul_8"
# src_v="mul_8_wallace"
src_v="mul_8_filter_lsb_col_3_dadda"
src_tb_v="mult_tb"
out_vvd_file="$log_dir/run_v.out"
out_vcd_file="$log_dir/aaaa"

# iverilog -g2012 -o $out_vvd_file "${working_dir}/${src_v}.v" "${working_dir}/${src_tb_v}.v"
# echo $?

vvp $out_vvd_file +vcd=${out_vcd_file}.vcd > "${out_vcd_file}-vec.res"
echo $out_vvd_file +vcd=$out_vcd_file.vcd 
# rm $out_vvd_file


