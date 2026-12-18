package deepluckyblock.client;

import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelManager;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.ItemEnchantments;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ModelEvent;

/** Client-only model lookup; it never changes an ItemStack or a save. */
@EventBusSubscriber(modid = "deep_lucky_block", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class EnchantedBookModels {
    private record Variant(ResourceLocation enchantment, int level, ModelResourceLocation model) {}

    // Add a variant here only when its JSON model and approved texture both exist.
    // Order determines the visible enchantment on a book containing several.
    // An empty list deliberately preserves the normal model for every book.
    private static final List<Variant> VARIANTS = List.of();

    private EnchantedBookModels() {}

    @SubscribeEvent
    public static void registerModels(ModelEvent.RegisterAdditional event) {
        for (Variant variant : VARIANTS) event.register(variant.model());
    }

    public static BakedModel resolve(ItemStack stack, BakedModel original) {
        if (VARIANTS.isEmpty() || !stack.is(Items.ENCHANTED_BOOK)) return original;
        ItemEnchantments stored = stack.get(DataComponents.STORED_ENCHANTMENTS);
        if (stored == null || stored.isEmpty()) return original;
        ModelManager manager = Minecraft.getInstance().getModelManager();
        for (Variant variant : VARIANTS) {
            for (Holder<Enchantment> holder : stored.keySet()) {
                if (stored.getLevel(holder) != variant.level()) continue;
                ResourceLocation key = holder.unwrapKey().map(k -> k.location()).orElse(null);
                if (!variant.enchantment().equals(key)) continue;
                BakedModel model = manager.getModel(variant.model());
                // Missing or unbaked assets must never turn existing books purple.
                if (model != null && model != manager.getMissingModel()) return model;
            }
        }
        return original;
    }
}
