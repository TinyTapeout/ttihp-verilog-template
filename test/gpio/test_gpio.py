import cocotb
from cocotb.triggers import Timer


@cocotb.test()
async def test_pad_input_output_and_direction_mapping(dut):
    dut.pad_in.value = 0b10100110
    dut.core_out.value = 0b01011001
    dut.core_dir.value = 0b11110000
    await Timer(1, unit="ns")
    assert int(dut.sampled_in.value) == 0b10100110
    assert int(dut.pad_out.value) == 0b01011001
    assert int(dut.pad_oe.value) == 0b11110000
