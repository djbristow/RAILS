var mongoose = require('mongoose');
var Schema = mongoose.Schema;

var integer = {
    type: Number,
    required: true,
    validate: {
        validator: Number.isInteger,
        message: '{PATH} must be an integer'
    }
};

var breakdown = new Schema({
    baseRetailValue: integer,
    couplerAddOn: integer,
    dccDecoderAddOn: integer,
    dccLaborAddOn: integer,
    rfidTagAddOn: integer,
    wheelAddOn: integer
}, { _id: false, strict: false });

var context = new Schema({
    aarCode: { type: String, required: true },
    carType: { type: String, required: true },
    insideLengthFt: integer,
    itemNumber: { type: String, required: true },
    manufacturer: { type: String, required: true },
    numAxles: integer,
    project: { type: String, required: true },
    purchaseDate: { type: Date, required: true },
    purchaseUnitCost: { type: Schema.Types.Double, required: true },
    roadName: { type: String, required: true },
    roadNumber: { type: String, required: true },
    scale: { type: String, required: true }
}, { _id: false, strict: false });

var modifications = new Schema({
    customDetails: { type: String, required: true },
    dccMode: { type: String, required: true },
    decoderModel: { type: Schema.Types.Mixed, required: true },
    kadeeCouplers: { type: Boolean, required: true },
    metalWheels: { type: Boolean, required: true },
    rfidTag: { type: Boolean },
    rfidTagType: { type: String, enum: ['DISC', 'GLASS'] }
}, { _id: false, strict: false });

var valuation = new Schema({
    agentVersion: { type: String, required: true },
    confidence: { type: String, required: true },
    method: { type: String, required: true },
    needsManualReview: { type: Boolean, required: true },
    recalculate: { type: Boolean, required: true, default: false },
    rationale: { type: String, required: true },
    valuedAt: { type: Date, required: true }
}, { _id: false, strict: false });

// JSON Schema requires strings to be present but permits empty strings.
[context, modifications, valuation].forEach(function (schema) {
    schema.eachPath(function (path, schemaType) {
        if (schemaType.instance === 'String') {
            schemaType.checkRequired = function (value) {
                return typeof value === 'string';
            };
        }
    });
});
modifications.path('decoderModel').checkRequired = function (value) {
    return value === null || typeof value === 'string';
};

var ReplacementCost = new Schema({
    breakdown: { type: breakdown, required: true },
    context: { type: context, required: true },
    modifications: { type: modifications, required: true },
    purchaseId: { type: Schema.Types.ObjectId, required: true },
    repCost: integer,
    rollingstockId: { type: Schema.Types.ObjectId, required: true },
    valuation: { type: valuation, required: true }
}, { strict: false });

module.exports = mongoose.model('ReplacementCost', ReplacementCost, 'replacementCosts');
