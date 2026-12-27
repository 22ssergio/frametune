from rag_engine.retriever import retrieve_rules


def test_low_vram_rules_do_not_appear_on_large_gpus():
    matches = retrieve_rules(vram_mb=8192, is_wsl2=False, query="memoria de vídeo", limit=10)
    ids = [m.id for m in matches]
    assert "vram-2gb-textures" not in ids
    assert "fps-60-scaling" not in ids


def test_low_vram_rules_apply_on_small_gpus():
    matches = retrieve_rules(vram_mb=2048, is_wsl2=True, query="memoria de vídeo", limit=10)
    ids = [m.id for m in matches]
    assert ids[0] == "vram-2gb-textures"
    assert "fps-60-scaling" in ids
    assert "wsl2-simulation" in ids


def test_unknown_vram_keeps_general_rules_without_cap_bonus():
    matches = retrieve_rules(vram_mb=None, is_wsl2=False, query="memoria de vídeo", limit=10)
    ids = [m.id for m in matches]
    assert "vram-2gb-textures" in ids
    assert all(m.score <= 2 for m in matches)  # sin bonus de +3 por umbral de VRAM
