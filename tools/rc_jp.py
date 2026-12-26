"""Optional correction for the Japanese AN9J costume TP calculation."""
from apply_japanese_patch_v11g import SIZE, TARGET as V11G
from build_issue24_25 import sha
from build_v11b import require
from issue29_npc import assemble


TP = 0x7604


def overlay(base):
    require(len(base) == SIZE and sha(base) == V11G, "Expected released v1.1g")
    before = base[TP:TP+4]
    require(before == bytes.fromhex("40000130"), "Unexpected costume TP instructions")
    # r0=(2*current+1)*new_max, r1=new_max, r7=old_max. Round to nearest
    # before the original division by 2*old_max. Preserve zero and full TP.
    after = assemble("subs r0,r0,r1\nadds r0,r0,r7", TP)
    require(len(after) == 4, "Unexpected TP instruction width")
    result = bytearray(base)
    result[TP:TP+4] = after
    return bytes(result), [dict(owner="costume_tp_ratio", offset=TP, end=TP+4,
                                before_sha256=sha(before), after_sha256=sha(after))]
