package deepluckyblock.util;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.enchantment.Enchantment;

/** Limits levels created by normal mod gameplay without changing registry or command limits. */
public final class NormalEnchantLevels {
    private static final int NORMAL_MAX = 10;

    private NormalEnchantLevels() {}

    public static int maximum(Enchantment enchantment, ResourceLocation id) {
        int declared = Math.max(1, enchantment.getMaxLevel());
        return id != null && "deep_lucky_block".equals(id.getNamespace())
                ? Math.min(declared, NORMAL_MAX) : declared;
    }

    /** Do not reduce an item which already carries a command-created high level. */
    public static int increase(Enchantment enchantment, int current, int proposed) {
        ResourceLocation id = DeepEnchant.getKeySafe(enchantment);
        if (id == null || !"deep_lucky_block".equals(id.getNamespace())) return proposed;
        if (proposed <= current) return proposed;
        return Math.max(current, Math.min(proposed, maximum(enchantment, id)));
    }
}
