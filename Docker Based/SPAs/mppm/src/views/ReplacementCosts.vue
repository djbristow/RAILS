<template>
  <v-app class="xx">
    <v-container>
      <v-card>
        <v-card-title>Replacement Costs</v-card-title>
        <v-card-actions>
          <v-btn @click="addReplacementCost()" width="200">Add Replacement Cost</v-btn>
        </v-card-actions>
        <v-text-field
          v-model="search"
          prepend-inner-icon="mdi-magnify"
          label="Search"
          single-line
          hide-details
        ></v-text-field>
        <v-data-table
          :headers="headers"
          :items="replacementCosts"
          :search="search"
          item-key="item._id"
          density="compact"
        >
          <template v-slot:item.breakdown="{ item }">
            <v-btn
              size="small"
              color="blue"
              @click="showBreakdown(item)"
            >
              View
            </v-btn>
          </template>
          <template v-slot:item.context="{ item }">
            <v-btn
              size="small"
              color="blue"
              @click="showContext(item)"
            >
              View
            </v-btn>
          </template>
          <template v-slot:item.modifications="{ item }">
            <v-btn
              size="small"
              color="blue"
              @click="showModifications(item)"
            >
              View
            </v-btn>
          </template>
          <template v-slot:item.repCost="{ item }">
            <span>{{ cnvtMoney(item.repCost) }}</span>
          </template>
          <template v-slot:item.valuation="{ item }">
            <v-btn
              size="small"
              color="blue"
              @click="showValuation(item)"
            >
              View
            </v-btn>
          </template>
          <template v-slot:item.actions="{ item }">
            <v-icon color="blue darken-1" @click="editReplacementCost(item)"
              >mdi-pencil</v-icon
            >
            <v-icon color="red darken-1" @click="deleteReplacementCost(item)"
              >mdi-delete</v-icon
            >
          </template>
        </v-data-table>

        <!-- Dialogs for displaying nested data -->
        <v-dialog v-model="breakdownDialog" width="600">
          <v-card v-if="selectedItem">
            <v-card-title>Breakdown</v-card-title>
            <v-card-text>
              <v-container>
                <v-row>
                  <v-col cols="6">
                    <strong>Base Retail Value:</strong> {{ cnvtMoney(selectedItem.breakdown.baseRetailValue) }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Coupler Add-On:</strong> {{ cnvtMoney(selectedItem.breakdown.couplerAddOn) }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>DCC Decoder Add-On:</strong> {{ cnvtMoney(selectedItem.breakdown.dccDecoderAddOn) }}
                  </v-col>
                  <v-col cols="6">
                    <strong>DCC Labor Add-On:</strong> {{ cnvtMoney(selectedItem.breakdown.dccLaborAddOn) }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>RFID Tag Add-On:</strong> {{ cnvtMoney(selectedItem.breakdown.rfidTagAddOn) }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Wheel Add-On:</strong> {{ cnvtMoney(selectedItem.breakdown.wheelAddOn) }}
                  </v-col>
                </v-row>
              </v-container>
            </v-card-text>
            <v-card-actions>
              <v-spacer></v-spacer>
              <v-btn @click="breakdownDialog = false" color="primary">Close</v-btn>
            </v-card-actions>
          </v-card>
        </v-dialog>

        <v-dialog v-model="contextDialog" width="600">
          <v-card v-if="selectedItem">
            <v-card-title>Context</v-card-title>
            <v-card-text>
              <v-container>
                <v-row>
                  <v-col cols="6">
                    <strong>AAR Code:</strong> {{ selectedItem.context.aarCode }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Car Type:</strong> {{ selectedItem.context.carType }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Inside Length (ft):</strong> {{ selectedItem.context.insideLengthFt }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Item Number:</strong> {{ selectedItem.context.itemNumber }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Manufacturer:</strong> {{ selectedItem.context.manufacturer }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Number of Axles:</strong> {{ selectedItem.context.numAxles }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Project:</strong> {{ selectedItem.context.project }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Purchase Date:</strong> {{ formatDate(selectedItem.context.purchaseDate) }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Purchase Unit Cost:</strong> {{ cnvtMoney(selectedItem.context.purchaseUnitCost) }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Road Name:</strong> {{ selectedItem.context.roadName }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Road Number:</strong> {{ selectedItem.context.roadNumber }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Scale:</strong> {{ selectedItem.context.scale }}
                  </v-col>
                </v-row>
              </v-container>
            </v-card-text>
            <v-card-actions>
              <v-spacer></v-spacer>
              <v-btn @click="contextDialog = false" color="primary">Close</v-btn>
            </v-card-actions>
          </v-card>
        </v-dialog>

        <v-dialog v-model="modificationsDialog" width="600">
          <v-card v-if="selectedItem">
            <v-card-title>Modifications</v-card-title>
            <v-card-text>
              <v-container>
                <v-row>
                  <v-col cols="6">
                    <strong>Custom Details:</strong> {{ selectedItem.modifications.customDetails }}
                  </v-col>
                  <v-col cols="6">
                    <strong>DCC Mode:</strong> {{ selectedItem.modifications.dccMode }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Decoder Model:</strong> {{ selectedItem.modifications.decoderModel }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Kadee Couplers:</strong> {{ selectedItem.modifications.kadeeCouplers ? 'Yes' : 'No' }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Metal Wheels:</strong> {{ selectedItem.modifications.metalWheels ? 'Yes' : 'No' }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>RFID Tag:</strong> {{ selectedItem.modifications.rfidTag == null ? 'Not specified' : selectedItem.modifications.rfidTag ? 'Yes' : 'No' }}
                  </v-col>
                  <v-col cols="6">
                    <strong>RFID Tag Type:</strong> {{ selectedItem.modifications.rfidTagType ?? 'Not specified' }}
                  </v-col>
                </v-row>
              </v-container>
            </v-card-text>
            <v-card-actions>
              <v-spacer></v-spacer>
              <v-btn @click="modificationsDialog = false" color="primary">Close</v-btn>
            </v-card-actions>
          </v-card>
        </v-dialog>

        <v-dialog v-model="valuationDialog" width="600" :persistent="savingRecalculate">
          <v-card v-if="selectedItem">
            <v-card-title>Valuation</v-card-title>
            <v-card-text>
              <v-container>
                <v-row>
                  <v-col cols="6">
                    <strong>Agent Version:</strong> {{ selectedItem.valuation.agentVersion }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Confidence:</strong> {{ selectedItem.valuation.confidence }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Method:</strong> {{ selectedItem.valuation.method }}
                  </v-col>
                  <v-col cols="6">
                    <strong>Needs Manual Review:</strong> {{ selectedItem.valuation.needsManualReview ? 'Yes' : 'No' }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="12">
                    <strong>Rationale:</strong>
                    <div class="mt-2">{{ selectedItem.valuation.rationale }}</div>
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <strong>Valued At:</strong> {{ formatDate(selectedItem.valuation.valuedAt) }}
                  </v-col>
                </v-row>
                <v-row>
                  <v-col cols="6">
                    <v-checkbox v-model="recalculate" label="Recalculate" :disabled="savingRecalculate"></v-checkbox>
                  </v-col>
                </v-row>
                <v-alert v-if="recalculateError" type="error">{{ recalculateError }}</v-alert>
              </v-container>
            </v-card-text>
            <v-card-actions>
              <v-spacer></v-spacer>
              <v-btn @click="valuationDialog = false" color="primary" :disabled="savingRecalculate">Close</v-btn>
              <v-btn @click="saveRecalculate" color="primary" :loading="savingRecalculate">Save</v-btn>
            </v-card-actions>
          </v-card>
        </v-dialog>

        <v-dialog v-model="editReplacementCostDialog">
          <dialog-edit-replacement-cost
            :replacement-cost="editableReplacementCost"
            @closeEditDialog="editReplacementCostDialog = false"
          />
        </v-dialog>

        <v-dialog v-model="deleteReplacementCostDialog">
          <dialog-delete-replacement-cost
            :replacement-cost="editableReplacementCost"
            @closeDeleteDialog="deleteReplacementCostDialog = false"
          />
        </v-dialog>

        <v-dialog v-model="addReplacementCostDialog">
          <dialog-add-replacement-cost
            @closeAddDialog="addReplacementCostDialog = false"
          />
        </v-dialog>
      </v-card>
    </v-container>
  </v-app>
</template>

<script setup>
import { computed, ref, onMounted } from "vue";
import { useReplacementCostsStore } from "@/stores/replacementCosts";
import { usePurchasesStore } from "@/stores/purchases";
import { formatReplacementCostDate as formatDate } from "@/services/ReplacementCostDate";
import DialogEditReplacementCost from "@/components/dialogs/DialogEditReplacementCost.vue";
import DialogDeleteReplacementCost from "@/components/dialogs/DialogDeleteReplacementCost.vue";
import DialogAddReplacementCost from "@/components/dialogs/DialogAddReplacementCost.vue";

const replacementCostsStore = useReplacementCostsStore();
const purchasesStore = usePurchasesStore();
const editReplacementCostDialog = ref(false);
const deleteReplacementCostDialog = ref(false);
const addReplacementCostDialog = ref(false);
const editableReplacementCost = ref(null);
const selectedItem = ref(null);

const breakdownDialog = ref(false);
const contextDialog = ref(false);
const modificationsDialog = ref(false);
const valuationDialog = ref(false);
const recalculate = ref(false);
const recalculateError = ref("");
const savingRecalculate = ref(false);

const headers = [
  { title: "Breakdown", key: "breakdown", sortable: false },
  { title: "Context", key: "context", sortable: false },
  { title: "Modifications", key: "modifications", sortable: false },
  { title: "Purchase Number", key: "purchaseNumber" },
  { title: "Rep Cost", key: "repCost", align: 'end' },
  { title: "Rolling Stock", key: "rollingStock" },
  { title: "Valuation", key: "valuation", sortable: false },
  { title: "Actions", key: "actions", sortable: false },
];

const search = ref("");

const replacementCosts = computed(() => {
  const purchaseNumbers = new Map(
    purchasesStore.purchases.map((purchase) => [purchase._id, purchase.num])
  );
  return replacementCostsStore.replacementCosts.map((cost) => {
    const purchaseId = typeof cost.purchaseId === "string"
      ? cost.purchaseId
      : cost.purchaseId?.$oid;
    return {
      ...cost,
      purchaseNumber: purchaseId ? (purchaseNumbers.get(purchaseId) ?? "Purchase not found") : "",
      rollingStock: [cost.context?.roadName, cost.context?.roadNumber]
        .filter((value) => value != null && value !== "")
        .join(" "),
    };
  });
});

onMounted(async () => {
  await replacementCostsStore.GET_REPLACEMENT_COSTS();
});

const cnvtMoney = (money) => {
  if (!money) return "$0.00";
  let USDollar = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  });
  return USDollar.format(money);
};

const showBreakdown = (item) => {
  selectedItem.value = item;
  breakdownDialog.value = true;
};

const showContext = (item) => {
  selectedItem.value = item;
  contextDialog.value = true;
};

const showModifications = (item) => {
  selectedItem.value = item;
  modificationsDialog.value = true;
};

const showValuation = (item) => {
  selectedItem.value = item;
  recalculate.value = item.valuation.recalculate ?? false;
  recalculateError.value = "";
  valuationDialog.value = true;
};

const saveRecalculate = async () => {
  savingRecalculate.value = true;
  recalculateError.value = "";
  try {
    await replacementCostsStore.updateRecalculate(selectedItem.value._id, recalculate.value);
    valuationDialog.value = false;
  } catch (error) {
    recalculateError.value = "Unable to save the Recalculate flag.";
    console.error("Error saving Recalculate flag:", error);
  } finally {
    savingRecalculate.value = false;
  }
};

const addReplacementCost = () => {
  addReplacementCostDialog.value = true;
};

const deleteReplacementCost = (item) => {
  editableReplacementCost.value = item;
  deleteReplacementCostDialog.value = true;
};

const editReplacementCost = (item) => {
  editableReplacementCost.value = replacementCostsStore.GET_REPLACEMENT_COST_BY_ID(item._id);
  editReplacementCostDialog.value = true;
};
</script>
