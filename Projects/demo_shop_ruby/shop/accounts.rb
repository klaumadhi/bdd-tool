module Shop
  class Accounts
    def initialize
      @users = {}
    end

    def register(name)
      @users[name] = { logged_in: false }
    end

    def login(name)
      raise KeyError, "unknown customer #{name}" unless @users.key?(name)

      @users[name][:logged_in] = true
    end

    def logged_in?(name)
      @users.key?(name) && @users[name][:logged_in]
    end
  end
end
