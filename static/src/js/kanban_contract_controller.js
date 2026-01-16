/** @odoo-module */

import { registry } from "@web/core/registry";
import { KanbanController } from "@web/views/kanban/kanban_controller";
import { kanbanView } from "@web/views/kanban/kanban_view";

export class contractOWLKanbanButtons extends KanbanController {
    setup() {
        super.setup();
    }

    importContractKanban() {
        this.actionService.doAction({
            type: 'ir.actions.client',
            tag: 'import',
            params: {
                model: 'hr.contract',
            },
        });
    }

    createContractKanban() {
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
export const contractKanbanController = {
    ...kanbanView,
    Controller: contractOWLKanbanButtons,
};

registry.category("views").add("hr.contract.kanban.buttons", contractKanbanController);
