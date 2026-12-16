#!/usr/bin/env python3
"""Garde statique T563 : portees d'Extension, maledictions, traductions et miroir.
Ne remplace pas une compilation ni un essai des evenements de jeu.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVA = ROOT / 'src/main/java/deepluckyblock'

def read(path):
    return path.read_text(encoding='utf-8')

def main():
    attr = read(JAVA / 'enchantments/RealAttributeModifierHandler.java')
    section = attr.split('int ext = lvl(stack, "extension");', 1)[1].split('int shortReach', 1)[0]
    assert 'Attributes.ATTACK_DAMAGE' not in section
    assert 'Attributes.ENTITY_INTERACTION_RANGE, "extension_entity_reach", 1.0 * ext, ADD, mh' in section
    assert 'Attributes.BLOCK_INTERACTION_RANGE, "extension_block_reach", 1.5 * ext, ADD, mh' in section
    gen = read(JAVA / 'procedures/GenerateLuckyItemProcedure.java')
    power = gen.split('OFFENSIVE_POWER_WEIGHTS = Map.ofEntries(', 1)[1].split(');', 1)[0]
    assert 'deep_lucky_block:extension' not in power
    skills = read(JAVA / 'enchantments/WeaponSkill.java')
    assert not re.search(r'put\s*\(\s*WeaponVisualEffectId\.SPECTRAL_REACH\s*,\s*"extension"', skills)
    visuals = read(JAVA / 'enchantments/WeaponVisualEffectId.java')
    registration = re.search(r'register\(SPECTRAL_REACH,([^;]+);', visuals).group(1)
    assert '"extension"' not in registration
    universal = read(JAVA / 'enchantments/UniversalEnchantmentHandler.java')
    assert 'getArmorEnchantLvl(player, "deep_lucky_block:curse_of_the_glass_boned_champion")' not in universal
    undead = universal.split('int unCurse =', 1)[1].split('int ovCurse =', 1)[0]
    assert 'event.getEntity().getType().is(net.minecraft.tags.EntityTypeTags.UNDEAD)' in undead
    assert 'event.setAmount(event.getAmount() * (undead ? 0.4f : 0.6f))' in undead
    equipment = read(JAVA / 'enchantments/EquipmentExpansionHandler.java')
    assert 'if(glass>0)e.setAmount(e.getAmount()*(1f+1.0f*glass));' in equipment
    assert 'if(glassOut>0)e.setAmount(e.getAmount()*(1f+.50f*glassOut));' in equipment
    for level, outgoing, incoming in ((1, 1.5, 2.0), (2, 2.0, 3.0), (3, 2.5, 4.0)):
        assert 1 + .5 * level == outgoing
        assert 1 + 1.0 * level == incoming
    langs = json.loads(read(ROOT / 'deep_lucky_block-neoforge-1.21.1.mcreator'))['language_map']
    for lang in ('fr_fr', 'en_us'):
        for folder in ('assets/deep_lucky_block/lang', 'deepluckyblock_patch/lang'):
            data = json.loads(read(ROOT / 'src/main/resources' / folder / (lang + '.json')))
            assert data == langs[lang], (folder, lang)
    fr = langs['fr_fr']['enchantment.deep_lucky_block.extension.desc']
    en = langs['en_us']['enchantment.deep_lucky_block.extension.desc']
    assert all(x in fr for x in ('+1', '+1,5', 'aucun dégât'))
    assert all(x in en for x in ('+1', '+1.5', 'no additional damage'))
    key = 'enchantment.deep_lucky_block.curse_of_the_glass_boned_champion.desc'
    assert '+50 %/niv.' in langs['fr_fr'][key] and '+100 %/niv.' in langs['fr_fr'][key]
    assert '+50 %/level' in langs['en_us'][key] and '+100 %/level' in langs['en_us'][key]
    mirror = ROOT / 'src/main/resources/deepluckyblock_patch/FIXES_MCREATOR/src/main/java/deepluckyblock'
    for relative in ('enchantments/EquipmentExpansionHandler.java', 'enchantments/RealAttributeModifierHandler.java', 'enchantments/UniversalEnchantmentHandler.java',
                     'enchantments/WeaponSkill.java', 'enchantments/WeaponVisualEffectId.java',
                     'procedures/GenerateLuckyItemProcedure.java', 'util/CombatStatsCalculator.java'):
        assert (JAVA / relative).read_bytes() == (mirror / relative).read_bytes(), relative
    print('extensioncursecheck : OK (garde statique, pas un test en jeu)')

if __name__ == '__main__':
    main()
