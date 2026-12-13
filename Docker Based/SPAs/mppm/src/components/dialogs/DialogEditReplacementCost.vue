<template>
  <v-card width="1000">
    <v-card-title class="headline">Update Replacement Cost</v-card-title>
    <v-card-text>
      <v-container>
        <!-- Purchase and Rolling Stock Info Section -->
        <v-row>
          <v-col cols="6">
            <v-text-field 
              v-model="purchaseNumber" 
              label="Purchase Number" 
              required
              @update:model-value="purchaseNumberEdited = true"
              @blur="lookupPurchase"
              hint="Enter the purchase number to look up"
            ></v-text-field>
            <small v-if="purchaseError" class="text-error">{{ purchaseError }}</small>
            <small v-if="purchaseFound" class="text-success">✓ Purchase found</small>
          </v-col>
          <v-col cols="6">
            <v-text-field v-model.number="repCost" label="Rep Cost" type="number"></v-text-field>
          </v-col>
        </v-row>

        <!-- Rolling Stock Info Section -->
        <v-row>
          <v-col cols="6">
            <v-text-field 
              v-model="roadName" 
              label="Road Name" 
              required
              hint="e.g., Santa Fe, Rock Island"
            ></v-text-field>
          </v-col>
          <v-col cols="6">
            <v-text-field 
              v-model="roadNumber" 
              label="Road Number" 
              required
              @blur="lookupRollingStock"
              hint="e.g., 42, 1050"
            ></v-text-field>
            <small v-if="rollingStockError" class="text-error">{{ rollingStockError }}</small>
            <small v-if="rollingStockFound" class="text-success">✓ Rolling stock found</small>
          </v-col>
        </v-row>

        <!-- Breakdown Section -->
        <v-expansion-panels class="mt-4">
          <v-expansion-panel title="Breakdown">
            <template v-slot:text>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.baseRetailValue" label="Base Retail Value" type="number"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.couplerAddOn" label="Coupler Add-On" type="number"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.dccDecoderAddOn" label="DCC Decoder Add-On" type="number"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.dccLaborAddOn" label="DCC Labor Add-On" type="number"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.rfidTagAddOn" label="RFID Tag Add-On" type="number"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model.number="breakdown.wheelAddOn" label="Wheel Add-On" type="number"></v-text-field>
                </v-col>
              </v-row>
            </template>
          </v-expansion-panel>

          <!-- Context Section -->
          <v-expansion-panel title="Context">
            <template v-slot:text>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="context.aarCode" label="AAR Code"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model="context.carType" label="Car Type"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model.number="context.insideLengthFt" label="Inside Length (ft)" type="number"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model="context.itemNumber" label="Item Number"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="context.manufacturer" label="Manufacturer"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model.number="context.numAxles" label="Number of Axles" type="number"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="context.project" label="Project"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field
                    :model-value="dateInputValue(context.purchaseDate)"
                    @update:model-value="context.purchaseDate = $event"
                    :error-messages="dateError(context.purchaseDate)"
                    label="Purchase Date"
                    type="date"
                  ></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model.number="context.purchaseUnitCost" label="Purchase Unit Cost" type="number"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model="context.scale" label="Scale"></v-text-field>
                </v-col>
              </v-row>
            </template>
          </v-expansion-panel>

          <!-- Modifications Section -->
          <v-expansion-panel title="Modifications">
            <template v-slot:text>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="modifications.customDetails" label="Custom Details"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model="modifications.dccMode" label="DCC Mode"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="modifications.decoderModel" label="Decoder Model"></v-text-field>
                </v-col>
                <v-col cols="3">
                  <v-checkbox v-model="modifications.kadeeCouplers" label="Kadee Couplers"></v-checkbox>
                </v-col>
                <v-col cols="3">
                  <v-checkbox v-model="modifications.metalWheels" label="Metal Wheels"></v-checkbox>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-checkbox v-model="modifications.rfidTag" label="RFID Tag"></v-checkbox>
                </v-col>
                <v-col cols="6">
                  <v-select v-model="modifications.rfidTagType" :items="['DISC', 'GLASS']" label="RFID Tag Type" clearable></v-select>
                </v-col>
              </v-row>
            </template>
          </v-expansion-panel>

          <!-- Valuation Section -->
          <v-expansion-panel title="Valuation">
            <template v-slot:text>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="valuation.agentVersion" label="Agent Version"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-text-field v-model="valuation.confidence" label="Confidence"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field v-model="valuation.method" label="Method"></v-text-field>
                </v-col>
                <v-col cols="6">
                  <v-checkbox v-model="valuation.needsManualReview" label="Needs Manual Review"></v-checkbox>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="12">
                  <v-textarea v-model="valuation.rationale" label="Rationale"></v-textarea>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="6">
                  <v-text-field
                    :model-value="dateInputValue(valuation.valuedAt)"
                    @update:model-value="valuation.valuedAt = $event"
                    :error-messages="dateError(valuation.valuedAt)"
                    label="Valued At"
                    type="date"
                  ></v-text-field>
                </v-col>
              </v-row>
            </template>
          </v-expansion-panel>
        </v-expansion-panels>
      </v-container>
    </v-card-text>
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn
        @click="$emit('closeEditDialog')"
        color="red darken-1"
        text
      >
        Cancel
      </v-btn>
      <v-btn @click="updateReplacementCost" text color="blue">
        Save
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { ref, watch } from "vue";
import { useReplacementCostsStore } from "@/stores/replacementCosts";
import { usePurchasesStore } from "@/stores/purchases";
import PpService from "@/services/PpService";
import { getReplacementCostChanges } from "@/services/ReplacementCostChanges";
import { formatReplacementCostDate } from "@/services/ReplacementCostDate";

const props = defineProps({
  replacementCost: Object,
});

const emit = defineEmits(["closeEditDialog"]);
const replacementCostsStore = useReplacementCostsStore();
const purchasesStore = usePurchasesStore();
let originalReplacementCost = null;

const dateInputValue = (value) => {
  const formatted = formatReplacementCostDate(value);
  return formatted === "Invalid date" ? "" : formatted;
};
const dateError = (value) => formatReplacementCostDate(value) === "Invalid date" ? "Invalid date" : "";

// Lookup fields
const purchaseNumber = ref("");
const purchaseNumberEdited = ref(false);
const purchaseId = ref("");
const purchaseFound = ref(false);
const purchaseError = ref("");

const roadName = ref("");
const roadNumber = ref("");
const rollingstockId = ref("");
const rollingStockFound = ref(false);
const rollingStockError = ref("");

const repCost = ref(0);
const breakdown = ref({
  baseRetailValue: 0,
  couplerAddOn: 0,
  dccDecoderAddOn: 0,
  dccLaborAddOn: 0,
  rfidTagAddOn: 0,
  wheelAddOn: 0,
});
const context = ref({
  aarCode: "",
  carType: "",
  insideLengthFt: 0,
  itemNumber: "",
  manufacturer: "",
  numAxles: 0,
  project: "",
  purchaseDate: "",
  purchaseUnitCost: 0,
  roadName: "",
  roadNumber: "",
  scale: "",
});
const modifications = ref({
  customDetails: "",
  dccMode: "",
  decoderModel: "",
  kadeeCouplers: false,
  metalWheels: false,
});
const valuation = ref({
  agentVersion: "",
  confidence: "",
  method: "",
  needsManualReview: false,
  rationale: "",
  valuedAt: "",
});

const populatePurchaseNumber = () => {
  const id = typeof purchaseId.value === "string"
    ? purchaseId.value
    : purchaseId.value?.$oid;
  const purchase = id ? purchasesStore.GET_PURCHASE_BY_ID(id) : undefined;
  purchaseNumber.value = purchase?.num ?? "";
  purchaseFound.value = Boolean(purchase);
};

watch(
  () => props.replacementCost,
  (newVal) => {
    if (newVal) {
      originalReplacementCost = JSON.parse(JSON.stringify(newVal));
      purchaseId.value = newVal.purchaseId;
      purchaseNumberEdited.value = false;
      purchaseError.value = "";
      populatePurchaseNumber();
      
      roadName.value = newVal.context?.roadName || "";
      roadNumber.value = newVal.context?.roadNumber || "";
      rollingstockId.value = newVal.rollingstockId;
      rollingStockFound.value = true;
      
      repCost.value = newVal.repCost;
      breakdown.value = { ...newVal.breakdown };
      context.value = { ...newVal.context };
      modifications.value = { ...newVal.modifications };
      valuation.value = { ...newVal.valuation };
    }
  },
  { immediate: true }
);

watch(
  () => purchasesStore.purchases,
  () => {
    if (props.replacementCost && !purchaseNumberEdited.value) {
      populatePurchaseNumber();
    }
  }
);

const lookupPurchase = async () => {
  if (!purchaseNumberEdited.value) return;

  if (!purchaseNumber.value) {
    purchaseFound.value = false;
    purchaseError.value = "";
    return;
  }

  try {
    purchaseError.value = "";
    const res = await PpService.getPurByNumber(purchaseNumber.value);
    if (res.data) {
      purchaseId.value = res.data._id;
      purchaseFound.value = true;
      context.value.purchaseUnitCost = res.data.unitcost || 0;
    } else {
      purchaseFound.value = false;
      purchaseError.value = "Purchase number not found";
    }
  } catch (error) {
    purchaseFound.value = false;
    purchaseError.value = "Error looking up purchase number";
    console.error("Purchase lookup error:", error);
  }
};

const lookupRollingStock = async () => {
  if (!roadName.value || !roadNumber.value) {
    rollingStockFound.value = false;
    rollingStockError.value = "";
    return;
  }

  try {
    rollingStockError.value = "";
    const res = await PpService.getRollingStockByRoadInfo(roadName.value, roadNumber.value);
    if (res.data) {
      rollingstockId.value = res.data._id;
      rollingStockFound.value = true;
      context.value.roadName = roadName.value;
      context.value.roadNumber = roadNumber.value;
    } else {
      rollingStockFound.value = false;
      rollingStockError.value = "Rolling stock not found";
    }
  } catch (error) {
    rollingStockFound.value = false;
    rollingStockError.value = "Error looking up rolling stock";
    console.error("Rolling stock lookup error:", error);
  }
};

const updateReplacementCost = async () => {
  const updated = {
    _id: props.replacementCost._id,
    rollingstockId: rollingstockId.value,
    purchaseId: purchaseId.value,
    repCost: repCost.value,
    breakdown: breakdown.value,
    context: context.value,
    modifications: modifications.value,
    valuation: valuation.value,
  };
  
  try {
    const changes = getReplacementCostChanges(originalReplacementCost, updated);
    if (Object.keys(changes).length) {
      await replacementCostsStore.UPDATE_REPLACEMENT_COST(updated._id, changes);
    }
    emit("closeEditDialog");
  } catch (error) {
    alert("Error updating replacement cost: " + (error.response?.data?.error || error.message));
    console.error("Update error:", error);
  }
};
</script>
