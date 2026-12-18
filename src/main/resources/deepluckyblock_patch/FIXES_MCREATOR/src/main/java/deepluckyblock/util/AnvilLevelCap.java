package deepluckyblock.util;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.ItemEnchantments;

/** Restricts only newly increased mod enchantments on an anvil result. */
public final class AnvilLevelCap {
    private AnvilLevelCap() {}

    public static ItemStack apply(ItemStack leftStack, ItemStack rightStack, ItemStack result) {
        if (result.isEmpty()) return result;
        ItemEnchantments output = EnchantmentHelper.getEnchantmentsForCrafting(result);
        if (output.isEmpty()) return result;
        ItemEnchantments left = EnchantmentHelper.getEnchantmentsForCrafting(leftStack);
        ItemEnchantments right = EnchantmentHelper.getEnchantmentsForCrafting(rightStack);
        Map<Holder<Enchantment>, Integer> changes = new HashMap<>();
        for (Holder<Enchantment> holder : output.keySet()) {
            ResourceLocation id = holder.unwrapKey().map(key -> key.location()).orElse(null);
            if (id == null || !"deep_lucky_block".equals(id.getNamespace())) continue;
            int existing = Math.max(left.getLevel(holder), right.getLevel(holder));
            int limit = Math.max(existing, NormalEnchantLevels.maximum(holder.value(), id));
            if (output.getLevel(holder) > limit) changes.put(holder, limit);
        }
        if (changes.isEmpty()) return result;
        ItemStack capped = result.copy();
        EnchantmentHelper.updateEnchantments(capped, mutable -> changes.forEach(mutable::set));
        return capped;
    }
}
