package deepluckyblock.mixin;

import deepluckyblock.client.EnchantedBookModels;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Change only model selection; keep Minecraft/NeoForge transforms and glint. */
@Mixin(ItemRenderer.class)
public abstract class EnchantedBookModelMixin {
    @Inject(method = "getModel", at = @At("RETURN"), cancellable = true)
    private void deepLuckyBlock$bookModel(ItemStack stack, Level level, LivingEntity entity, int seed,
                                          CallbackInfoReturnable<BakedModel> cir) {
        BakedModel original = cir.getReturnValue();
        BakedModel selected = EnchantedBookModels.resolve(stack, original);
        if (selected != original) cir.setReturnValue(selected);
    }
}
