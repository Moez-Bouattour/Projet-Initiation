/** @odoo-module */

import { ListController } from "@web/views/list/list_controller";
import { registry } from "@web/core/registry";
import { listView } from "@web/views/list/list_view";

export class contractOWLListController extends ListController {
    setup() {
        super.setup();
    }

    onImportContracts() {
        this.actionService.doAction({
            type: 'ir.actions.client',
            tag: 'import',
            params: {
                model: 'hr.contract',
            },
        });
    }

    onCreateContracts() {
        this.actionService.doAction({
            type: 'ir.actions.act_window',
            res_model: 'hr.contract',
            view_mode: 'form',
            views: [[false, 'form']],
            target: 'current',
            context: {
                default_state: 'draft',
            },
        });
    }

}

const viewRegistry = registry.category("views");

export const contractListController = {
    ...listView,
    Controller: contractOWLListController,
};

viewRegistry.add("contractListController", contractListController);
