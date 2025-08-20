import random
import numpy as np


def create_input_name(pp):
    return f"{'not ' if pp[0] == 'not' else ''}{pp[1][0]} & {pp[1][1]}"


def print_stage(stage, stage_idxs):
    for i in range(len(stage)):
        print(stage[i], "\t", len(stage[i]),stage_idxs[i])

    for i in range(len(stage)):
        print(len(stage[i]))
    print("\n\n\n")

def create_successive_matrix_heights(size):
    successive_matrix_heights = [2]
    for i in range(3, size):
        successive_matrix_heights.append(np.floor(successive_matrix_heights[-1]*1.5))
    successive_matrix_heights = np.array(successive_matrix_heights, np.double)

    return successive_matrix_heights

def find_matrix_successive_height(build_stage2, successive_matrix_heights):
    sizes = [len(x) for x in build_stage2]
    max_size = max(sizes)

    successive_height = successive_matrix_heights[-1]
    successive_height_idx = len(successive_matrix_heights) -1
    for i in range(len(successive_matrix_heights)-1):
        if successive_matrix_heights[i] < max_size <= successive_matrix_heights[i+1]:
            successive_height = successive_matrix_heights[i]
            successive_height_idx = i
            break

    return successive_height, successive_height_idx

class WallaceMultiplierAlgo:
    def __init__(self, log_dir = '/Users/alontetro/Development/NeoLogicVerilog/logs'):
        self.log_dir = log_dir

    def run(self):
        """
        14: 7(50*50) => 100
        7: 3(100*100) => 200 + 1(100)
        1: 1(200*100) => 300

        :return:
        """
        num_bits = 4
        x = "".join([str(random.randint(0, 1)) for _ in range(num_bits)])
        y = "".join([str(random.randint(0, 1)) for _ in range(num_bits)])
        # y = "0111100101111001011110010000"

        # x = "10101011"
        # y = "01111001"
        n_x = x  # to_2s_complement_positive(x, num_bits)
        n_y = y  # bin(y) #to_2s_complement_positive(y, num_bits)
        print(x, n_x)
        print(y, n_y)

        partial_product_matrix, partial_product_matrix_idx = self.create_partial_product(n_x, n_y, slow_mode=False, fill_mode=False)
        # ha_c, fa_c = 0, 0
        successive_matrix_heights = create_successive_matrix_heights(len(n_x) * 2)
        stage_1_successive_height, stage_1_successive_height_idx = find_matrix_successive_height(partial_product_matrix,
                                                                                                 successive_matrix_heights)
        print_stage(partial_product_matrix, partial_product_matrix_idx)

        ha_c, fa_c = 0, 0
        stage_idx = 0
        out_first_stage, out_first_stage_idxs, ha_c, fa_c = self.dadda_reduction_stage(stage_idx, partial_product_matrix.copy(),
                                                                                  partial_product_matrix_idx.copy(),
                                                                                  stage_1_successive_height, successive_matrix_heights[stage_1_successive_height_idx - 1], ha_c, fa_c)
        print_stage(out_first_stage, out_first_stage_idxs)
        stage_successive_height = 100
        while stage_successive_height > 2:
            stage_successive_height, stage_successive_height_idx = find_matrix_successive_height(
                out_first_stage_idxs,
                successive_matrix_heights)

            # stage_2_successive_height_idx = stage_1_successive_height_idx - 1
            # stage_2_successive_height = successive_matrix_heights[stage_2_successive_height_idx]
            stage_idx += 1
            out_2_stage, out_2_stage_idxs, ha_c, fa_c = self.dadda_reduction_stage(stage_idx,
                                                                                   out_first_stage,
                                                                                   out_first_stage_idxs,
                                                                                   stage_successive_height,
                                                                                   successive_matrix_heights[stage_successive_height_idx - 1],
                                                                                   ha_c,
                                                                                   fa_c)
            # print_stage(out_2_stage, out_2_stage_idxs)
            print([len(x) for x in out_2_stage_idxs])
            # stage_1_successive_height_idx = stage_2_successive_height_idx

            out_first_stage = out_2_stage
            out_first_stage_idxs = out_2_stage_idxs


        architecture_stages = self.build_architecture(out_2_stage, out_2_stage_idxs)
        partial_products = self.generate_code(architecture_stages, partial_product_matrix_idx, ha_c, fa_c)

        for i in range(len(out_2_stage_idxs)):
            if len(out_2_stage_idxs[i]) == 0:
                continue

            if not out_2_stage_idxs[i][0][0] == "not" and not out_2_stage_idxs[i][0][0] == "s" and not out_2_stage_idxs[i][0][0] == "a":
                if "_ha_" in out_2_stage_idxs[i][0][0] or "_fa_" in out_2_stage_idxs[i][0][0]:
                    sn = out_2_stage_idxs[i][0][0].split("_")
                    print(f"temp_a[{i}] = {sn[1]}_{'sum' if sn[0] == 's' else 'carry'}[{sn[2]}]")
                else:
                    print(out_2_stage_idxs[i][0][0])
            else:
                i_name = create_input_name(out_2_stage_idxs[i][0])

                if i_name in partial_products:
                    sn = f"temp_a[{i}] = partial_product[{partial_products[i_name]}]"
                    print(sn)
                    # print(out_2_stage_idxs[i][0], i_name)
                else:
                    print(out_2_stage_idxs[i][0], i_name)
            if len(out_2_stage_idxs[i]) > 1:
                if not out_2_stage_idxs[i][1][0] == "not" and not out_2_stage_idxs[i][1][0] == "s" and not out_2_stage_idxs[i][1][0] == "a":
                    print(out_2_stage_idxs[i][1][0])
                else:
                    i_name = create_input_name(out_2_stage_idxs[i][1])
                    if i_name in partial_products:
                        sn = f"temp_b[{i}] = partial_product[{partial_products[i_name]}]"
                        print(sn)
                    else:
                        print(out_2_stage_idxs[i][1], "----", i_name)

            print("\n")


    def generate_code(self, architecture_stages, partial_product_matrix_idx, ha_c, fa_c):
        pp_count = [0]
        partial_products = {}

        def rec_0(in_p, pp_count):
            if in_p[0] == 'a':
                return
            elif in_p[0] == 's':
                if not f"{in_p[1][0]} & {in_p[1][1]}" in partial_products:
                    partial_products[f"{in_p[1][0]} & {in_p[1][1]}"] = pp_count[0]
                    pp_count[0] += 1
            elif in_p[0] == 'not':
                if not f"not {in_p[1][0]} & {in_p[1][1]}" in partial_products:
                    partial_products[f"not {in_p[1][0]} & {in_p[1][1]}"] = pp_count[0]
                    pp_count[0] += 1
            else:
                for p in in_p[1]:
                    print(in_p)
                    rec_0(p, pp_count)

            print()

        pp_count = [0]
        for i in range(len(partial_product_matrix_idx)):
            for p in partial_product_matrix_idx[i]:
                rec_0(p, pp_count)


        stages_count = max(architecture_stages.keys())

        pp_stage = architecture_stages[0]
        pp_code = []
        for pp in pp_stage:
            inputs = pp[1]

            input_name = f"{'not ' if pp[0] == 'not' else ''}{pp[1][0]} & {pp[1][1]}"
            ps = f"{'not (' if pp[0] == 'not' else ''}"
            pe = ')' if pp[0] == 'not' else ''
            input_idx = partial_products[input_name]
            a_split = inputs[0].split("_")
            b_split = inputs[1].split("_")
            if len(a_split) == 1:
                print(pp, "Error 0")
                continue

            if len(b_split) == 1:
                print(pp, "Error 1")
                continue
            line = f"partial_products[{input_idx}].next = {ps}a[{a_split[1]}] & b[{b_split[1]}]{pe}"
            pp_code.append([input_idx, line])


        pp_code = sorted(pp_code, key=lambda x: x[0])
        with open(f"{self.log_dir}/pp.txt", "w") as f:
            for line in pp_code:
                f.writelines([line[1] + "\n"])

        print()
        half_adders = {}
        full_adders = {}
        consts = {}
        def create_input_name(pp):
            return f"{'not ' if pp[0] == 'not' else ''}{pp[1][0]} & {pp[1][1]}"

        nh_c = 0
        nf_c = 0
        for stage_i in range(1, max(architecture_stages.keys()) + 1):
            stage = architecture_stages[stage_i]
            stage_fa_lines = []
            stage_ha_lines = []
            for p in stage:
                p0_parts = p[0].split("_")
                if 'ha' in p[0]:

                    x_0 = p[1][0]
                    x_1 = p[1][1]

                    names = []
                    for x in [x_0, x_1]:
                        name = create_input_name(x)
                        if name in partial_products:
                            name_pi = partial_products[name]
                            name = f"p_{name_pi}"

                        else:
                            if name == '1 & 1':
                                name = 'const_1'
                                consts[name] = 0
                            else:
                                x0_split = x[0].split("_")
                                name = "_".join(x0_split[:-1])

                        names.append(name)

                    x_0_name, x_1_name = names
                    line = f'ha_{p0_parts[2]} = HalfAdder({x_0_name}, {x_1_name}, ha_sum[{p0_parts[2]}], ha_carry[{p0_parts[2]}])'
                    half_adders[int(p0_parts[2])] = line
                    if not [int(p0_parts[2]), line, (x_0_name, x_1_name)] in stage_ha_lines:
                        nh_c += 1

                        stage_ha_lines.append([int(p0_parts[2]), line, (x_0_name, x_1_name)])
                elif 'fa' in p[0]:
                    x_0 = p[1][0]
                    x_1 = p[1][1]
                    x_2 = p[1][2]

                    names = []
                    for x in [x_0, x_1, x_2]:
                        name = create_input_name(x)
                        if name in partial_products:
                            name_pi = partial_products[name]
                            pi_name = f"p_{name_pi}"
                            names.append(pi_name)
                        else:
                            if name == '1 & 1':
                                name = 'const_1'
                                consts[name] = 0
                            else:
                                x0_split = x[0].split("_")
                                name = "_".join(x0_split[:-1])

                            names.append(name)


                    x_0_name, x_1_name, x_2_name = names
                    line = f'fa_{p0_parts[2]} = FullAdder({x_0_name}, {x_1_name}, {x_2_name}, fa_sum[{p0_parts[2]}], fa_carry[{p0_parts[2]}])'
                    full_adders[int(p0_parts[2])] = line
                    if not [int(p0_parts[2]), line, (x_0_name, x_1_name, x_2_name)] in stage_fa_lines:
                        nf_c += 1

                        stage_fa_lines.append([int(p0_parts[2]), line, (x_0_name, x_1_name, x_2_name)])
                else:
                    a = 1 + 1
                    print("sd")


            stage_ha_lines.sort(key=lambda x: x[0])
            stage_fa_lines.sort(key=lambda x: x[0])

            stage_inputs = []
            stage_body = []
            stage_outputs = []
            with open(f"{self.log_dir}/stage_{stage_i}.txt", "w") as f:
                for line in stage_ha_lines:

                    stage_inputs.append(line[-1])
                    stage_body.append("\t" + line[1] + "\n")
                    stage_outputs.append(f"ha_{line[0]}")
                    f.writelines([line[1] + "\n"])

                f.writelines(["\n\n\n\n"])
                for line in stage_fa_lines:
                    stage_inputs.append(line[-1])
                    stage_body.append("\t" + line[1] + "\n")
                    stage_outputs.append(f"fa_{line[0]}")

                    f.writelines([line[1] + "\n"])

            if len(stage_ha_lines) > 0:
                stage_inputs.append(("ha_sum", "ha_carry"))

            if len(stage_fa_lines) > 0:
                stage_inputs.append(("fa_sum", "fa_carry"))

            input_lines = []
            with open(f"{self.log_dir}/stage_inputs_{stage_i}.txt", "w") as f:
                for inps in stage_inputs:
                    line = ", ".join(inps)
                    if inps == stage_inputs[-1]:
                        input_lines.append(line + "\n")
                    else:
                        input_lines.append(line + ",\n")

                # content = f"""stage3 = multiplier_stage3({"".join(input_lines)})
                #
                # """
                # f.writelines([content])
                f.writelines(input_lines)

            block_inputs_str = "".join(input_lines)
            block_body = "".join(stage_body)
            block_outputs = ", ".join(stage_outputs)
            space = "\t"
            generated_stage = f"""
@block
def multiplier_stage{stage_i}({block_inputs_str}):\n
{space[:len(space)//2]}{block_body}

{space}return {block_outputs}
"""
            with open(f"{self.log_dir}/stage_func_blocks_{stage_i}.txt", "w") as f:
                f.write(generated_stage)


            with open(f"{self.log_dir}/stage_func_inputs_{stage_i}.txt", "w") as f:
                lines = []
                for inps in stage_inputs:
                    for x in inps:
                        x_parts = x.split("_")
                        if x_parts[0] == 'p':
                            lines.append(f'partial_product[{x_parts[1]}], ')
                        elif x_parts[0] == 'const':
                            lines.append(f'{x},\n')
                        else:
                            if 'fa' in x_parts:
                                if x_parts[0] == 'c':
                                    lines.append(f'fa_carry[{x_parts[2]}], ')
                                else:
                                    if x_parts[0] == 'fa' and (x_parts[1] == "sum" or x_parts[1] == "carry"):
                                        pass
                                    else:
                                        lines.append(f'fa_sum[{x_parts[2]}], ')
                            elif 'ha' in x_parts:
                                if x_parts[0] == 'c':
                                    lines.append(f'ha_carry[{x_parts[2]}], ')
                                else:
                                    if x_parts[0] == 'ha' and (x_parts[1] == "sum" or x_parts[1] == "carry"):
                                        pass
                                    else:
                                        lines.append(f'ha_sum[{x_parts[2]}], ')
                            else:
                                print()

                    lines.append("\n")
                    # input_lines.append(line + ",\n")

                if len(stage_ha_lines) > 0:
                    lines.append("ha_sum,\n")
                    if len(stage_fa_lines) > 0:
                        lines.append("ha_carry,\n")
                    else:
                        lines.append("ha_carry\n")

                if len(stage_fa_lines) > 0:
                    lines.append("fa_sum,\n")
                    lines.append("fa_carry\n")

                content = f"""stage{stage_i} = multiplier_stage{stage_i}({"".join(lines)})

                """
                f.writelines([content])
                # f.writelines(lines)
        return partial_products

        # for i in range(stages_count):
        #     if i == 0:
        #         stage = architecture_stages[i]
        #         stage_inputs = [partial_products[f"{'not ' if x[0] == 'not' else ''}{x[1]} & {x[2]}"] for x in stage]
        #         stage_ns = [x for x in stage]
        #
        #     print()

    def build_architecture(self, final_stage, final_stage_idx):
        architecture_stages = {}

        def rec_build(p):
            if type(p) is str:
                return

            if p[0] == 'a':
                return
            elif p[0] == 's':
                if not p[-1] in architecture_stages:
                    architecture_stages[p[-1]] = set()

                architecture_stages[p[-1]].add(p)
            else:
                if not p[-1] in architecture_stages:
                    architecture_stages[p[-1]] = set()

                architecture_stages[p[-1]].add(p)

                for pp in p[1]:
                    # if p[-1] in architecture_stages and p in architecture_stages[p[-1]]:
                    #     continue
                    rec_build(pp)

        for ps in final_stage_idx:
            for p in ps:
                if p[-1] in architecture_stages and p in architecture_stages[p[-1]]:
                    continue

                rec_build(p)


        return architecture_stages
        # print(architecture_stages[0])

    def add_half_adder(self, x0, x1, x0_i, x1_i, i, ha_c, partial_product_matrix, partial_product_matrix_idx):
        stage = max(x0_i[-1], x1_i[-1]) + 1

        partial_product_matrix[i].insert(-1, (f"s_ha_{ha_c}_{stage}", (x0, x1), stage))
        partial_product_matrix_idx[i].insert(-1, (f"s_ha_{ha_c}_{stage}", (x0_i, x1_i), stage))
        if i + 1 < len(partial_product_matrix):
            partial_product_matrix[i + 1].insert(-1, (f"c_ha_{ha_c}_{stage}", (x0_i, x1_i), stage))
            partial_product_matrix_idx[i + 1].insert(-1, (f"c_ha_{ha_c}_{stage}", (x0_i, x1_i), stage))

    def add_full_adder(self, x0, x1, x2, x0_i, x1_i, x2_i, i, fa_c, partial_product_matrix, partial_product_matrix_idx):
        stage = max([x0_i[-1], x1_i[-1], x2_i[-1]]) + 1

        partial_product_matrix[i].insert(-1, (f"s_fa_{fa_c}_{stage}", (x0, x1, x2), stage))
        partial_product_matrix_idx[i].insert(-1, (f"s_fa_{fa_c}_{stage}", (x0_i, x1_i, x2_i), stage))
        if i + 1 < len(partial_product_matrix):
            partial_product_matrix[i + 1].insert(-1, (f"c_fa_{fa_c}_{stage}", (x0_i, x1_i, x2_i), stage))
            partial_product_matrix_idx[i + 1].insert(-1, (f"c_fa_{fa_c}_{stage}", (x0_i, x1_i, x2_i), stage))


    def create_partial_product(self, n_x, n_y, slow_mode=True, signed=False, fill_mode=False):
        # np.array(n_x)
        # print(n_x, n_y)
        x_np = np.array(list(n_x), dtype="int")
        y_np = np.array(list(n_y), dtype="int")

        s_space = 0
        start_space = " " * len(y_np) * 2

        partial_product_matrix = [[] for x in range(len(x_np)*2)]
        partial_product_matrix_idx = [[] for x in range(len(x_np)*2)]

        for i, yb in enumerate(y_np[::-1]):
            pp_str = ' '.join(map(str, yb * x_np))

            last = None
            idx = None
            for j, xb in enumerate(reversed(x_np)):
                # print(j, xb)
                idx = j + s_space // 2
                partial_product_matrix[idx] += [xb]
                # if j < 7 or (j==7 and i==0):
                last = (xb, ("s", (f"a_{j}", f"b_{i}"), 0))
                partial_product_matrix_idx[idx].append((last[-1]))

                # else:
                #     partial_product_matrix_idx[idx].append(("not", f"a_{j}", f"b_{i}"))

            if slow_mode and signed:
                for j in range(idx + 1, len(y_np) * 2 - 1):
                    partial_product_matrix[j] += [last[0]]
                    partial_product_matrix_idx[j].append(last[-1])



            # print(start_space[s_space:], pp_str)
            s_space += 2

        if not slow_mode and signed:
            partial_product_matrix_idx = self.extand_baugh_wooley_tree(partial_product_matrix_idx, num_bits=len(x_np))

        if fill_mode:
            # -3: fa_c:  672 ha_c:  27
            # +1: fa_c:  672 ha_c:  27
            # +1: fa_c:  672 ha_c:  27
            del (partial_product_matrix_idx[len(x_np) - 1][0])
            del (partial_product_matrix_idx[len(x_np) - 0][0])
            del (partial_product_matrix_idx[len(x_np) - 2][0])

            del (partial_product_matrix_idx[1][0])
            len(partial_product_matrix_idx[len(x_np) - 1])
            print()

        return [x.copy() for x in partial_product_matrix_idx], partial_product_matrix_idx

    def extand_baugh_wooley_tree(self, partial_product_matrix_idx, num_bits=8):
        print()
        for i in range(num_bits-1, 2*num_bits-2):
            print(partial_product_matrix_idx[i])
            for j in range(len(partial_product_matrix_idx[i]) - 1, 0, -1):
                partial_product_matrix_idx[i][j] = (('not'), ) + partial_product_matrix_idx[i][j][1:]
                break

            for j in range(len(partial_product_matrix_idx[i])):
                # temp = partial_product_matrix_idx[i]
                partial_product_matrix_idx[i][j] = (('not'),) + partial_product_matrix_idx[i][j][1:]
                break
        partial_product_matrix_idx[num_bits].insert(0, ('a' , ('1', '1'), 0)) #'1'  # if (x_bin[0] == '1') or (y_bin[0] == '1') else '0'
        partial_product_matrix_idx[2*num_bits-1].insert(0, ('a' , ('1', '1'), 0)) #'1'  # if (x_bin[0] == '1') or (y_bin[0] == '1') else '0'

        return partial_product_matrix_idx
        # return multiplication_tree_array

    def dadda_reduction_stage(self, stage_idx, partial_product_matrix, partial_product_matrix_idx, successive_height, next_successive_height, ha_c, fa_c, save_dict={}):
        out_first_stage = []
        out_first_stage_idxs = []

        is_found_a = False
        last_h = 0
        for i in range(len(partial_product_matrix)):
            s_h = len(partial_product_matrix[i])
            if s_h <= successive_height:
                if s_h > 2 and is_found_a  and s_h == successive_height:
                    if len(partial_product_matrix[i + 1]) < s_h:
                        for kk in range(1):
                            x0, x1, x2 = [partial_product_matrix[i].pop(0) for _ in range(3)]
                            x0_i, x1_i, x2_i = [partial_product_matrix_idx[i].pop(0) for _ in range(3)]

                            self.add_full_adder(x0, x1, x2, x0_i, x1_i, x2_i, i, fa_c, partial_product_matrix, partial_product_matrix_idx)
                            fa_c += 1
                    #     out_first_stage.append(partial_product_matrix[i].copy())
                    #     out_first_stage_idxs.append(partial_product_matrix_idx[i].copy())
                    #
                #     # break
                #     is_found_a = False
                out_first_stage.append(partial_product_matrix[i].copy())
                out_first_stage_idxs.append(partial_product_matrix_idx[i].copy())

                continue

            diff = s_h - successive_height
            while diff > 0:
                # print(ha_c, fa_c)
                is_found_a = True
                if diff % 2 == 1:
                    # if s_h > last_h:
                    #     print(i)
                        for kk in range(1):
                            x0, x1 = [partial_product_matrix[i].pop(0) for _ in range(2)]
                            x0_i, x1_i = [partial_product_matrix_idx[i].pop(0) for _ in range(2)]
                            self.add_half_adder(x0, x1, x0_i, x1_i, i, ha_c, partial_product_matrix, partial_product_matrix_idx)
                            ha_c += 1
                        diff -= 1
                else:
                    for kk in range(1):
                        x0, x1, x2 = [partial_product_matrix[i].pop(0) for _ in range(3)]
                        x0_i, x1_i, x2_i = [partial_product_matrix_idx[i].pop(0) for _ in range(3)]

                        self.add_full_adder(x0, x1, x2, x0_i, x1_i, x2_i, i, fa_c, partial_product_matrix, partial_product_matrix_idx)
                        fa_c += 1
                    diff -= 2

            out_first_stage.append(partial_product_matrix[i].copy())
            out_first_stage_idxs.append(partial_product_matrix_idx[i].copy())

        print(i, "fa_c: ", fa_c, "ha_c: ", ha_c)
        return out_first_stage, out_first_stage_idxs, ha_c, fa_c




WallaceMultiplierAlgo(log_dir="/project/cadscripts/NeoLogic-TeamScripts/verilog/logs").run()