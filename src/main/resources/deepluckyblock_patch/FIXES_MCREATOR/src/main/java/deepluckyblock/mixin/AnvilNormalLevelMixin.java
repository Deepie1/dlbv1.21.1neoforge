package deepluckyblock.mixin;

import deepluckyblock.util.AnvilLevelCap;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.ItemCombinerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Cap newly made anvil results, not the registry or either input stack. */
@Mixin(AnvilMenu.class)
public abstract class AnvilNormalLevelMixin extends ItemCombinerMenu {
    private AnvilNormalLevelMixin(MenuType<?> type, int id, Inventory inventory, ContainerLevelAccess access) {
        super(type, id, inventory, access);
    }

    @Inject(method = "createResult", at = @At("RETURN"))
    private void deepLuckyBlock$capAnvilResult(CallbackInfo ci) {
        ItemStack result = resultSlots.getItem(0);
        ItemStack capped = AnvilLevelCap.apply(inputSlots.getItem(0), inputSlots.getItem(1), result);
        if (capped == result) return;
        resultSlots.setItem(0, capped);
        broadcastChanges();
    }
}
