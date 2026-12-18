package deepluckyblock.mixin;

import deepluckyblock.util.NormalEnchantLevels;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Limit new enchanting-table selections without changing the enchantment registry. */
@Mixin(EnchantmentHelper.class)
public abstract class EnchantmentSelectionCapMixin {
    @Inject(method = "selectEnchantment", at = @At("RETURN"), cancellable = true)
    private static void deepLuckyBlock$capSelection(CallbackInfoReturnable<List<EnchantmentInstance>> cir) {
        List<EnchantmentInstance> selected = cir.getReturnValue();
        List<EnchantmentInstance> capped = null;
        for (int i = 0; i < selected.size(); i++) {
            EnchantmentInstance instance = selected.get(i);
            ResourceLocation id = instance.enchantment.unwrapKey().map(key -> key.location()).orElse(null);
            if (id == null || !"deep_lucky_block".equals(id.getNamespace())) continue;
            int max = NormalEnchantLevels.maximum(instance.enchantment.value(), id);
            if (instance.level <= max) continue;
            if (capped == null) capped = new ArrayList<>(selected);
            capped.set(i, new EnchantmentInstance(instance.enchantment, max));
        }
        if (capped != null) cir.setReturnValue(capped);
    }
}
