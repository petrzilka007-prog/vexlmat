var mapVexlmat = function (obj) {
  obj._data = _.clone(obj)
  return obj
}

var defaultValues = {
  name: 'My Vexlmat',
  fiat_currency: 'EUR',
  exchange_rate_provider: 'coinbase',
  fee: '0.00'
}

window.app = Vue.createApp({
  el: '#vue',
  mixins: [window.windowMixin],
  data: function () {
    return {
      checker: null,
      vexlmats: [],
      vexlmatsTable: {
        columns: [
          {
            name: 'api_key_id',
            align: 'left',
            label: 'API Key ID',
            field: 'api_key_id'
          },
          {
            name: 'name',
            align: 'left',
            label: 'Name',
            field: 'name'
          },
          {
            name: 'fiat_currency',
            align: 'left',
            label: 'Fiat Currency',
            field: 'fiat_currency'
          },
          {
            name: 'exchange_rate_provider',
            align: 'left',
            label: 'Exchange Rate Provider',
            field: 'exchange_rate_provider'
          },
          {
            name: 'fee',
            align: 'left',
            label: 'Fee (%)',
            field: 'fee'
          }
        ],
        pagination: {
          rowsPerPage: 10
        }
      },
      formDialog: {
        show: false,
        fiatCurrencies: _.keys(window.vexlmat_vars.fiat_currencies),
        exchangeRateProviders: _.keys(
          window.vexlmat_vars.exchange_rate_providers
        ),
        data: _.clone(defaultValues)
      }
    }
  },
  computed: {
    sortedVexlmats: function () {
      return this.vexlmats.sort(function (a, b) {
        // Sort by API Key ID alphabetically.
        var apiKeyId_A = a.api_key_id.toLowerCase()
        var apiKeyId_B = b.api_key_id.toLowerCase()
        return apiKeyId_A < apiKeyId_B ? -1 : apiKeyId_A > apiKeyId_B ? 1 : 0
      })
    }
  },
  methods: {
    getVexlmats: function () {
      var self = this
      LNbits.api
        .request(
          'GET',
          '/vexlmat/api/v1/vexlmats?all_wallets=true',
          this.g.user.wallets[0].adminkey
        )
        .then(function (response) {
          self.vexlmats = response.data.map(function (obj) {
            return mapVexlmat(obj)
          })
        })
        .catch(function (error) {
          clearInterval(self.checker)
          LNbits.utils.notifyApiError(error)
        })
    },
    closeFormDialog: function () {
      this.formDialog.data = _.clone(defaultValues)
    },
    exportConfigFile: function (vexlmatId) {
      var vexlmat = _.findWhere(this.vexlmats, {id: vexlmatId})
      var fieldToKey = {
        api_key_id: 'apiKey.id',
        api_key_secret: 'apiKey.key',
        api_key_encoding: 'apiKey.encoding',
        fiat_currency: 'fiatCurrency'
      }
      var lines = _.chain(vexlmat)
        .map(function (value, field) {
          var key = fieldToKey[field] || null
          return key ? [key, value].join('=') : null
        })
        .compact()
        .value()
      lines.push('callbackUrl=' + window.vexlmat_vars.callback_url)
      lines.push('shorten=true')
      var content = lines.join('\n')
      var status = Quasar.exportFile('bleskomat.conf', content, 'text/plain')
      if (status !== true) {
        Quasar.plugins.Notify.create({
          message: 'Browser denied file download...',
          color: 'negative',
          icon: null
        })
      }
    },
    openUpdateDialog: function (vexlmatId) {
      var vexlmat = _.findWhere(this.vexlmats, {id: vexlmatId})
      this.formDialog.data = _.clone(vexlmat._data)
      this.formDialog.show = true
    },
    sendFormData: function () {
      var wallet = _.findWhere(this.g.user.wallets, {
        id: this.formDialog.data.wallet
      })
      var data = _.omit(this.formDialog.data, 'wallet')
      if (data.id) {
        this.updateVexlmat(wallet, data)
      } else {
        this.createVexlmat(wallet, data)
      }
    },
    updateVexlmat: function (wallet, data) {
      var self = this
      LNbits.api
        .request(
          'PUT',
          '/vexlmat/api/v1/vexlmat/' + data.id,
          wallet.adminkey,
          _.pick(data, 'name', 'fiat_currency', 'exchange_rate_provider', 'fee')
        )
        .then(function (response) {
          self.vexlmats = _.reject(self.vexlmats, function (obj) {
            return obj.id === data.id
          })
          self.vexlmats.push(mapVexlmat(response.data))
          self.formDialog.show = false
        })
        .catch(function (error) {
          LNbits.utils.notifyApiError(error)
        })
    },
    createVexlmat: function (wallet, data) {
      var self = this
      LNbits.api
        .request('POST', '/vexlmat/api/v1/vexlmat', wallet.adminkey, data)
        .then(function (response) {
          self.vexlmats.push(mapVexlmat(response.data))
          self.formDialog.show = false
        })
        .catch(function (error) {
          LNbits.utils.notifyApiError(error)
        })
    },
    deleteVexlmat: function (vexlmatId) {
      var self = this
      var vexlmat = _.findWhere(this.vexlmats, {id: vexlmatId})
      LNbits.utils
        .confirmDialog(
          'Are you sure you want to delete "' + vexlmat.name + '"?'
        )
        .onOk(function () {
          LNbits.api
            .request(
              'DELETE',
              '/vexlmat/api/v1/vexlmat/' + vexlmatId,
              _.findWhere(self.g.user.wallets, {id: vexlmat.wallet}).adminkey
            )
            .then(function (response) {
              self.vexlmats = _.reject(self.vexlmats, function (obj) {
                return obj.id === vexlmatId
              })
            })
            .catch(function (error) {
              LNbits.utils.notifyApiError(error)
            })
        })
    }
  },
  created: function () {
    if (this.g.user.wallets.length) {
      var getVexlmats = this.getVexlmats
      getVexlmats()
      this.checker = setInterval(function () {
        getVexlmats()
      }, 20000)
    }
  }
})
