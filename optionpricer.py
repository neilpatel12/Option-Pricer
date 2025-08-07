#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jul 10 20:23:47 2024

@author: neilpatel
"""

from abc import ABC, abstractmethod

class PayOff(ABC):
    
    @abstractmethod #The @abstractmethod decorator enforces that the __call__ function must be instantiated for all classes that inherit PayOff
    def __call__ (self, spot: float) -> float:
        #PayOff fucntion goes here
        pass
    
class CallPayOff(PayOff):
    def __init__(self, strike: float) -> None:
        self._strike = strike
        
    def __call__(self, spot: float) -> float:
        return max(spot - self.strike, 0.0)
    
    @property # so we can call self.strike instead of self.strike(), since self._strike is semi-private
    def strike(self) -> float:
        return self._strike
    
class PutPayOff(PayOff):
    def __init__(self, strike: float) -> None:
        self._strike = strike
        
    def __call__(self, spot: float) -> float:
        return max(self.strike - spot, 0.0)
    
    @property
    def strike(self) -> float:
        return self._strike
    

from scipy.stats import norm
import numpy as np

class BlackScholesOptionPricer:
    
    def __init__(
            self, 
            payoff: PayOff,
            expiry: float,
            volatility: float,
            risk_free_rate: float,
            ) -> None:
        
        self.payoff = payoff
        self.expiry = expiry
        self.volatility = volatility
        self.risk_free_rate = risk_free_rate
        
    
    def get_price(
            self, 
            spot: float,
            ) -> float:
        strike = self.payoff.strike
        volatility_drift = 0.5 * np.power(self.volatility,2)
        sqrt_variance = self.volatility * np.sqrt(self.expiry)
        d1_numerator = np.log(spot/strike) + (self.risk_free_rate + volatility_drift) * self.expiry
        d1 = d1_numerator/ sqrt_variance
        d2 = d1 - sqrt_variance
        if isinstance(self.payoff, CallPayOff):
            return spot * norm.cdf(d1) - strike * np.exp(- self.risk_free_rate * self.expiry) * norm.cdf(d2)
        elif isinstance(self.payoff, PutPayOff):
            return strike * np.exp(- self.risk_free_rate * self.expiry) * norm.cdf(-d2) - spot * norm.cdf(-d1)
      

class MonteCarloOptionPricer:

    def __init__(
            self,
            payoff: PayOff,
            expiry: float,
            volatility: float,
            risk_free_rate: float,
            ) -> None:
        self.payoff = payoff
        self.expiry = expiry
        self.volatility = volatility
        self.risk_free_rate = risk_free_rate

    @property
    def payoffs(self):
        return self._payoffs
        
    def get_price(
            self,
            spot: float,
            num_simulations: int = 10000,
            ) -> float:
        expiry = self.expiry
        volatility = self.volatility
        risk_free_rate = self.risk_free_rate
        payoff = self.payoff

        drift = (risk_free_rate - 0.5 * volatility ** 2) * expiry
        diffusion = volatility * np.sqrt(expiry) * np.random.randn(num_simulations)
        stock_prices = spot * np.exp(drift + diffusion)
        self._payoffs = np.array([self.payoff(stock_price) for stock_price in stock_prices])

        option_price = np.exp(-risk_free_rate * expiry) * np.mean(self._payoffs)
        return option_price


# class MonteCarloOptionPricer:
    
#     def __init__(
#             self, 
#             payoff: PayOff,
#             expiry: float,
#             volatility: float,
#             risk_free_rate: float,
#             ) -> None:
        
#         self.payoff = payoff
#         self.expiry = expiry
#         self.volatility = volatility
#         self.risk_free_rate = risk_free_rate
    
    
#     @property
#     def payoffs(self):
#         return self._payoffs
        
        
#     def get_price(self,
#             spot: float,
#             num_simulations: int = 10000,
#             ) -> float:
        
#         expiry = self.expiry
#         volatility = self.volatility
#         risk_free_rate = self.risk_free_rate
        
#         drift = (self.risk_free_rate - 0.5 * self.volatility ** 2) * expiry
#         diffusion = volatility * np.sqrt(expiry) * np.random.randn(num_simulations)
#         stock_prices = spot * np.exp(drift + diffusion)
        
#         self._payoffs = np.array([self.payoff(stock_price) for stock_price in stock_prices])
        
#         option_price = np.exp(- risk_free_rate * expiry)* np.mean(payoffs) # discounting to present
        
#         return option_price
    

class BinaryCallPayOff(PayOff):
    def __init__(self, strike: float) -> None:
        self._strike = strike
        
    def __call__(self, spot: float) -> float:
        # if spot - self.strike>0:
        #     return 1
        # else:
        #     return 0
        return float(spot - self.strike>0) # 1.0 if true, 0.0 if false
    @property
    def strike(self) -> float:
        return self._strike
    

class BinaryPutPayOff(PayOff):
    def __init__(self, strike: float) -> None:
        self._strike = strike
        
    def __call__(self, spot: float) -> float:
        # if self.strike - spot>0:
        #     return 1
        # else:
        #     return 0
        return float(self.strike - spot>0) # 1.0 if true, 0.0 if false
    
    @property
    def strike(self) -> float:
        return self._strike
    
    
class BinMonteCarloOptionPricer:
    
    def __init__(
            self, 
            payoff: PayOff,
            expiry: float,
            volatility: float,
            risk_free_rate: float,
            ) -> None:
        
        self.payoff = payoff
        self.expiry = expiry
        self.volatility = volatility
        self.risk_free_rate = risk_free_rate
    
    def get_price(
            self,
            spot: float,
            num_simulations: int = 10000,
            ) -> float:
        
        payoff = self.payoff
        expiry = self.expiry
        volatility = self.volatility
        risk_free_rate = self.risk_free_rate
        
        drift = (self.risk_free_rate - 0.5 * self.volatility ** 2) * expiry
        diffusion = volatility * np.sqrt(expiry) * np.random.randn(num_simulations)
        stock_prices = spot * np.exp(drift + diffusion)
        payoffs = np.array([self.payoff(stock_price) for stock_price in stock_prices])
        bin_payoffs = [1 if x > 0 else 0 for x in payoffs]
        
        bin_option_price = np.exp(- risk_free_rate * expiry)* np.mean(bin_payoffs) # discounting to present
        
        return bin_option_price
        
    
class PathDependentPayOff(ABC): # need this parent class as original parent class is for float spot price instead of array of path
    
    @abstractmethod
    def __call__(self, path: np.array) -> float:
        pass
  
class MCPathDependentOptionPricer:
    
    def __init__(
            self,
            payoff: PathDependentPayOff,
            expiry: float,
            volatility: float,
            risk_free_rate: float,
            steps_per_path: int = 100, # number of steps in path
            ):
        self.payoff = payoff
        self.expiry = expiry
        self.volatility = volatility
        self.risk_free_rate = risk_free_rate
        self.steps_per_path = steps_per_path
    
    @property
    def price_paths(self):
        return self._price_paths
        
    @property
    def payoffs(self):
        return self._payoffs
        
    def get_price(
            self,
            spot: float,
            num_simulations = 10000,
            ) -> float:
        
        dt = self.expiry/self.steps_per_path
        drift = (self.risk_free_rate - 0.5 * self.volatility ** 2) * dt
        diffusion = self.volatility * np.sqrt(dt)
        
        random_shocks = np.random.randn(num_simulations, self.steps_per_path)
        
        price_paths = np.exp(drift + diffusion * random_shocks)
        
        initial_prices = np.full((num_simulations, 1), spot)
        price_paths = np.hstack([initial_prices, price_paths])
        self._price_paths = price_paths.cumprod(axis = 1)
        
        self._payoffs = np.array([self.payoff(path) for path in self._price_paths])
        average_payoff = np.mean(self._payoffs)
        discounted_price = np.exp(-self.risk_free_rate * self.expiry) * average_payoff
        
        return discounted_price

class UpAndInBarrierCallPayOff(PathDependentPayOff):
    
    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier
        
    def __call__(self, path: np.array) -> float:
        return (path >= self.barrier).any() * max(path[-1] - self.strike, 0) 
    # return max(final price - strike) if price ever rises above berrier value in history
    
    @property
    def strike(self) -> float:
        return self._strike
    
    @property
    def barrier(self) -> float:
        return self._barrier
    
    
class UpAndOutBarrierCallPayOff(PathDependentPayOff):
    
    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier
        
    def __call__(self, path: np.array) -> float:
        return (path < self.barrier).all() * max(path[-1] - self.strike, 0) 
    # return max(final price - strike) if all historical prices have been below barrier
    
    @property
    def strike(self) -> float:
        return self._strike
    
    @property
    def barrier(self) -> float:
        return self._barrier
    
class DownAndInBarrierCallPayOff(PathDependentPayOff):

    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier

    def __call__(self, path: np.array) -> float: #def __call__(self, spot: np.array) -> float:
        return (path <= self.barrier).any() * max(path[-1] - self.strike, 0)
    # return max(final price - strike) if any historical price have been below barrier

    @property
    def strike(self) -> float:
        return self._strike

    @property
    def barrier(self) -> float:
        return self._barrier


class DownAndOutBarrierCallPayOff(PathDependentPayOff):

    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier

    def __call__(self, path: np.array) -> float: #def __call__(self, spot: np.array) -> float:
        return (path >= self.barrier).all() * max(path[-1] - self.strike, 0)
    # return max(final price - strike) if historical prices have always been above barrier
    
    @property
    def strike(self) -> float:
        return self._strike

    @property
    def barrier(self) -> float:
        return self._barrier
    


class UpAndInBarrierPutPayOff(PathDependentPayOff):
    
    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier
        
    def __call__(self, path: np.array) -> float:
        return (path >= self.barrier).any() * max(self.strike - path[-1], 0) 
    # return max(final price - strike) if price ever rises above berrier value in history
    
    @property
    def strike(self) -> float:
        return self._strike
    
    @property
    def barrier(self) -> float:
        return self._barrier
    
    
class UpAndOutBarrierPutPayOff(PathDependentPayOff):
    
    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier
        
    def __call__(self, path: np.array) -> float:
        return (path < self.barrier).all() * max(self.strike - path[-1], 0) 
    # return max(final price - strike) if all historical prices have been below barrier
    
    @property
    def strike(self) -> float:
        return self._strike
    
    @property
    def barrier(self) -> float:
        return self._barrier
    
class DownAndInBarrierPutPayOff(PathDependentPayOff):

    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier

    def __call__(self, path: np.array) -> float: #def __call__(self, spot: np.array) -> float:
        return (path <= self.barrier).any() * max(self.strike - path[-1], 0)
    # return max(final price - strike) if any historical price have been below barrier

    @property
    def strike(self) -> float:
        return self._strike

    @property
    def barrier(self) -> float:
        return self._barrier


class DownAndOutBarrierPutPayOff(PathDependentPayOff):

    def __init__(
            self,
            strike: float,
            barrier: float,
            ) -> None:
        self._strike = strike
        self._barrier = barrier

    def __call__(self, path: np.array) -> float: #def __call__(self, spot: np.array) -> float:
        return (path >= self.barrier).all() * max(self.strike - path[-1], 0)
    # return max(final price - strike) if historical prices have always been above barrier
    
    @property
    def strike(self) -> float:
        return self._strike

    @property
    def barrier(self) -> float:
        return self._barrier


#%%

import matplotlib.pyplot as plt
def plot_prices(Pricer, Payoff, spot_prices, strike, expiry, volatility, risk_free_rate):
    
    prices = []
    for spot_price in spot_prices:
        pricer = Pricer(Payoff(strike), expiry, volatility, risk_free_rate)
        
        price = pricer.get_price(spot = spot_price)
        prices.append(price)
    plt.plot(spot_prices,prices, label = 'Call Price $\sigma$ = 0.05')
    plt.text(80,10, f' K = {strike} \n r = {risk_free_rate} \n $T$ = {expiry}', )
    # plt.plot(spot_prices, payoffs)
    plt.legend()
    
#%%

Pricer = BlackScholesOptionPricer
Payoff = CallPayOff
spot_prices = np.arange(80,120)
strike = 100
expiry = 1
volatility = 0.05
risk_free_rate = 0.03

plot_prices(Pricer, Payoff, spot_prices, strike, expiry, volatility, risk_free_rate)


#%%


monte_carlo_option_pricer = MonteCarloOptionPricer(
    payoff=CallPayOff(
        strike=100,
    ),
    expiry=1,
    volatility=0.05,
    risk_free_rate=0.03,
)
monte_carlo_option_pricer.get_price(spot=100)


# monte_carlo_option_pricer.get_payoffs()
#%%
    
import matplotlib.pyplot as plt
spot_prices = np.arange(80,120)
payoffs = [np.max([spot_price-100, 0]) for spot_price in spot_prices]
BS_option_prices = []
for spot_price in spot_prices:
    black_scholes_option_pricer = BlackScholesOptionPricer(
        payoff=CallPayOff(
            strike=100,
        ),
        expiry=1,
        volatility=0.05,
        risk_free_rate=0.03,
    )
    BS_option_price = black_scholes_option_pricer.get_price(spot=spot_price)
    BS_option_prices.append(BS_option_price)

plt.figure()
plt.plot(spot_prices,BS_option_prices, label = 'BS Call Price $\sigma$ = 0.05')
plt.text(80,10, ' K = 100 \n r = 0.03 \n $T$ = 1')
plt.plot(spot_prices, payoffs)
plt.legend()
    


#%%
black_scholes_option_pricer = BlackScholesOptionPricer(
    payoff=CallPayOff(
        strike=100,
    ),
    expiry=1,
    volatility=0.05,
    risk_free_rate=0.03,
)
black_scholes_option_pricer.get_price(spot=100)
# Returns: 3.786114





#%%
monte_carlo_option_pricer = MonteCarloOptionPricer(
    payoff=CallPayOff(
        strike=100,
    ),
    expiry=1,
    volatility=0.05,
    risk_free_rate=0.03,
)
monte_carlo_option_pricer.get_price(spot=100)

plt.figure()
plt.plot(monte_carlo_option_pricer.payoffs, 'x')
plt.plot([monte_carlo_option_pricer.get_price(spot=100)]*len(monte_carlo_option_pricer.payoffs), 'x')

# Returns: 3.778158
#%%
monte_carlo_option_pricer = MonteCarloOptionPricer(
    payoff=BinaryCallPayOff(
        strike=100,
    ),
    expiry=1,
    volatility=0.05,
    risk_free_rate=0.03,
)
monte_carlo_option_pricer.get_price(spot=100)
# Returns: 0.703864

#%%
mc_path_dependent_option_pricer = MCPathDependentOptionPricer(
    payoff=UpAndInBarrierCallPayOff(
        strike=100,
        barrier=105,
    ),
    expiry=1,
    volatility=0.05,
    risk_free_rate=0.03,
    steps_per_path=1000,
)
stock_prices = mc_path_dependent_option_pricer.get_price(100)

plt.figure()
for path in mc_path_dependent_option_pricer.price_paths:
    plt.plot(path)
plt.xlabel('timestep')
plt.ylabel('price')
#%%
plt.figure()
plt.plot(mc_path_dependent_option_pricer.payoffs)
# Returns: 3.423053








        
        
        