import { AuthStore } from './AuthStore'
import { WorkspaceStore } from './WorkspaceStore'

export class RootStore {
  auth: AuthStore
  workspace: WorkspaceStore

  constructor() {
    this.auth = new AuthStore(this)
    this.workspace = new WorkspaceStore()
  }

  async loadWorkspace() { await this.workspace.loadWorkspace() }
  reset() { this.workspace.reset() }
}

export const rootStore = new RootStore()
